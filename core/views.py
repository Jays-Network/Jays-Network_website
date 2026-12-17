import logging
import os
import re
from html import escape

import requests
from django.conf import settings
from django.contrib import messages
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import redirect, render

from django.db.models import Prefetch

from .models import (
    Certification, LabNode, LabService, LabStorage, Project, ProficiencyBar, Skill, SkillCategory,
)

logger = logging.getLogger(__name__)

# Telegram rejects messages over 4096 characters, so every field is capped.
FIELD_LIMITS = {
    "operator_id": 100,
    "subject": 150,
    "email": 254,
    "phone": 40,
    "message": 3000,
}


# --- TELEGRAM UPLINK ---
def send_telegram_message(text):
    """Send an HTML-formatted message to the Telegram group. Returns True on success.

    The caller must escape any user-supplied text with html.escape() first.
    """
    token = (settings.TELEGRAM_BOT_TOKEN or "").strip()
    chat_id = (settings.TELEGRAM_CHAT_ID or "").strip()
    if not token or not chat_id:
        logger.warning("UPLINK FAILED: Telegram credentials missing in settings/.env")
        return False

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=5,
        )
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        # Never log the URL: it contains the bot token.
        status = getattr(getattr(exc, "response", None), "status_code", "n/a")
        logger.warning("UPLINK FAILED: %s (HTTP %s)", type(exc).__name__, status)
        return False


def build_transmission(data):
    """Format the contact form fields as Telegram HTML. All user text is escaped."""
    e = {k: escape(v, quote=False) for k, v in data.items() if isinstance(v, str)}
    yes_no = lambda flag: "YES" if flag else "NO"  # noqa: E731
    return (
        "🚨 <b>INCOMING TRANSMISSION</b> 🚨\n\n"
        f"👤 <b>Operator:</b> <code>{e['operator_id']}</code>\n"
        f"📂 <b>Subject:</b> <code>{e['subject']}</code>\n"
        f"📧 <b>Email:</b> {e['email']}\n"
        f"📱 <b>Phone:</b> {e['phone']}\n"
        f"💬 <b>WhatsApp:</b> {yes_no(data['whatsapp_avail'])}   "
        f"✈️ <b>Telegram:</b> {yes_no(data['telegram_avail'])}\n\n"
        f"📝 <b>Payload:</b>\n{e['message']}"
    )


# --- VIEWS ---
def index(request):
    """Command center. Passes the public Supabase config for the live threat feed."""
    context = {
        "supabase_config": {
            "url": os.environ.get("SUPABASE_URL", ""),
            "key": os.environ.get("SUPABASE_KEY", ""),
        },
        "featured_projects": Project.objects.filter(is_published=True, featured=True)[:4],
        "skill_categories": SkillCategory.objects.filter(is_published=True).prefetch_related(
            Prefetch("skills", queryset=Skill.objects.filter(is_published=True))
        ),
        "proficiency_bars": ProficiencyBar.objects.filter(is_published=True),
        "lab_nodes": LabNode.objects.filter(is_published=True),
        "lab_services": LabService.objects.filter(is_published=True),
        "lab_storage": LabStorage.objects.filter(is_published=True).first(),
        "project_count": Project.objects.filter(is_published=True).count(),
        "cert_count": Certification.objects.filter(is_published=True).count(),
    }
    return render(request, "core/index.html", context)


def projects(request):
    return render(request, "core/projects.html", {
        "projects": Project.objects.filter(is_published=True),
    })


def certifications(request):
    return render(request, "core/certifications.html", {
        "certifications": Certification.objects.filter(is_published=True),
    })


def certificate_image(request, slug):
    """Serve a watermarked, low-res certificate image, but only to this site's own pages.

    Direct navigation, hotlinking and download managers are refused. This cannot stop a
    screenshot, but it keeps the file from being a plain, linkable, saveable URL.
    """
    if not re.fullmatch(r"[a-z0-9-]{1,40}", slug):
        raise Http404
    dest = request.headers.get("Sec-Fetch-Dest")
    site = request.headers.get("Sec-Fetch-Site")
    if dest is not None:
        allowed = dest == "image" and site == "same-origin"
    else:  # older browsers: fall back to the Referer
        host = request.get_host()
        allowed = (request.headers.get("Referer") or "").startswith((f"https://{host}/", f"http://{host}/"))
    if not allowed:
        return HttpResponseForbidden("Certificates are view-only.")
    path = settings.CERT_PRIVATE_DIR / "web" / f"{slug}.jpg"
    if not path.is_file():
        raise Http404
    resp = FileResponse(open(path, "rb"), content_type="image/jpeg")
    resp["Cache-Control"] = "private, no-store, max-age=0"
    resp["Content-Disposition"] = "inline"
    resp["X-Robots-Tag"] = "noindex, noimageindex, noarchive, nosnippet"
    resp["Cross-Origin-Resource-Policy"] = "same-origin"
    return resp


def privacy_policy(request):
    return render(request, "core/privacy.html")


def contact(request):
    if request.method == "POST":
        # Honeypot: real visitors never see or fill this field.
        if request.POST.get("website"):
            messages.success(request, "UPLINK SUCCESSFUL. TRANSMISSION SENT.")
            return redirect("contact")

        data = {
            k: (request.POST.get(k) or "").replace("\r\n", "\n").strip()[:limit]
            for k, limit in FIELD_LIMITS.items()
        }
        data["whatsapp_avail"] = bool(request.POST.get("whatsapp_avail"))
        data["telegram_avail"] = bool(request.POST.get("telegram_avail"))

        if not all(data[k] for k in ("operator_id", "subject", "email", "message")):
            messages.error(request, "TRANSMISSION REJECTED. REQUIRED FIELDS MISSING.")
            return render(request, "core/contact.html", {"form_data": data}, status=400)

        if send_telegram_message(build_transmission(data)):
            messages.success(request, "UPLINK SUCCESSFUL. TRANSMISSION SENT.")
        else:
            messages.error(request, "UPLINK INTERRUPTED. TRY AGAIN OR USE DIRECT MAIL.")
            return render(request, "core/contact.html", {"form_data": data}, status=502)
        return redirect("contact")

    return render(request, "core/contact.html")
