"""Local threat feed: protected ingest endpoint, public read-only JSON, retention.

SENTINEL_EDGE (or any log shipper) POSTs events with a shared secret. Raw IP addresses are
masked immediately and never stored. See docs/threat-feed.md.
"""
import hmac
import ipaddress
import json
import logging
import re
from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db.models import Count
from django.http import JsonResponse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import ThreatEvent

logger = logging.getLogger(__name__)

MAX_BODY_BYTES = 32 * 1024
MAX_EVENTS_PER_REQUEST = 50
ALLOWED_ACTIONS = {"BLOCKED", "BLOCKED_444", "DROPPED", "BANNED", "CHALLENGED"}
KIND_RE = re.compile(r"^[A-Z0-9_]{2,24}$")
SOURCE_RE = re.compile(r"^[a-z0-9_]{2,24}$")
COUNTRY_RE = re.compile(r"^[A-Za-z]{2}$")


def mask_ip(raw):
    """1.2.3.4 -> 1.2.3.x ; 2001:db8:1:2::5 -> 2001:db8:1::x ; anything else -> unknown."""
    try:
        ip = ipaddress.ip_address(str(raw).strip())
    except ValueError:
        return "unknown"
    if ip.version == 4:
        a, b, c, _ = str(ip).split(".")
        return f"{a}.{b}.{c}.x"
    h = ip.exploded.split(":")
    return f"{h[0]}:{h[1]}:{h[2]}::x"


def clean_path(raw):
    text = str(raw or "")
    text = re.sub(r"[^\x20-\x7E]", "", text)  # printable ASCII only, no control characters
    return text.strip()[:120]


def client_ip(request):
    return request.META.get("HTTP_CF_CONNECTING_IP") or request.META.get("REMOTE_ADDR", "unknown")


def rate_limited(request, scope, limit):
    """Fixed one-minute window per client address. Counts failed attempts too."""
    key = f"rl:{scope}:{client_ip(request)}"
    cache.add(key, 0, 60)
    try:
        return cache.incr(key) > limit
    except ValueError:  # key expired between add and incr
        cache.set(key, 1, 60)
        return False


def parse_event(item, now):
    """Validate one event dict. Returns a ThreatEvent (unsaved) or raises ValueError."""
    if not isinstance(item, dict):
        raise ValueError("event must be an object")
    kind = str(item.get("kind", "SCAN")).upper()
    if not KIND_RE.match(kind):
        raise ValueError("bad kind")
    source = str(item.get("source", "sentinel_edge")).lower()
    if not SOURCE_RE.match(source):
        raise ValueError("bad source")
    action = str(item.get("action", "BLOCKED")).upper()
    if action not in ALLOWED_ACTIONS:
        raise ValueError("bad action")
    country = str(item.get("country", "??"))
    country = country.upper() if COUNTRY_RE.match(country) else "??"
    when = now
    if item.get("time"):
        parsed = parse_datetime(str(item["time"]))
        if parsed is None:
            raise ValueError("bad time")
        if timezone.is_naive(parsed):
            parsed = timezone.make_aware(parsed, timezone.utc)
        if now - timedelta(hours=24) <= parsed <= now + timedelta(minutes=5):
            when = min(parsed, now)
    return ThreatEvent(
        created_at=when, source=source, kind=kind, action=action,
        path=clean_path(item.get("path")), ip_masked=mask_ip(item.get("ip", "")), country=country,
    )


def prune(now=None):
    """Delete events past the retention window, then cap the table at THREAT_MAX_ROWS."""
    now = now or timezone.now()
    deleted, _ = ThreatEvent.objects.filter(
        created_at__lt=now - timedelta(days=settings.THREAT_RETENTION_DAYS)
    ).delete()
    extra = ThreatEvent.objects.count() - settings.THREAT_MAX_ROWS
    if extra > 0:
        ids = list(ThreatEvent.objects.order_by("created_at").values_list("id", flat=True)[:extra])
        ThreatEvent.objects.filter(id__in=ids).delete()
        deleted += len(ids)
    return deleted


@csrf_exempt
@require_POST
def ingest(request):
    token = settings.THREAT_INGEST_TOKEN
    if not token:
        return JsonResponse({"error": "ingest disabled"}, status=503)
    if rate_limited(request, "ingest", settings.THREAT_INGEST_RATE_LIMIT):
        return JsonResponse({"error": "rate limited"}, status=429, headers={"Retry-After": "60"})
    supplied = request.META.get("HTTP_AUTHORIZATION", "")
    if not supplied.startswith("Bearer ") or not hmac.compare_digest(
        supplied[7:].encode(), token.encode()
    ):
        return JsonResponse({"error": "unauthorized"}, status=401)
    if len(request.body) > MAX_BODY_BYTES:
        return JsonResponse({"error": "body too large"}, status=413)
    try:
        payload = json.loads(request.body or b"{}")
    except ValueError:
        return JsonResponse({"error": "invalid json"}, status=400)
    items = payload.get("events") if isinstance(payload, dict) and "events" in payload else [payload]
    if not isinstance(items, list) or not items or len(items) > MAX_EVENTS_PER_REQUEST:
        return JsonResponse({"error": f"send 1 to {MAX_EVENTS_PER_REQUEST} events"}, status=400)
    now = timezone.now()
    try:
        events = [parse_event(i, now) for i in items]
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    ThreatEvent.objects.bulk_create(events)
    if cache.add("threat-prune", 1, 3600):  # at most hourly, no cron needed
        prune(now)
    return JsonResponse({"accepted": len(events)}, status=201)


@require_GET
def recent(request):
    since = timezone.now() - timedelta(hours=24)
    events = [
        {
            "id": e.id,
            "time": e.created_at.isoformat(),
            "kind": e.kind,
            "action": e.action,
            "path": e.path,
            "ip": e.ip_masked,
            "country": e.country,
        }
        for e in ThreatEvent.objects.all()[:20]
    ]
    response = JsonResponse({
        "events": events,
        "blocked_24h": ThreatEvent.objects.filter(created_at__gte=since).count(),
    })
    response["Cache-Control"] = "public, max-age=5"
    return response
