# Local threat feed

The home page LIVE_THREAT_FEED reads `GET /api/threats/recent/` (same origin). Events live in the
site's own database (`ThreatEvent`). Nothing from Supabase is used and no key is sent to the browser.

## Setup on the server
1. Generate a long random secret and add it to the live `.env`, then restart gunicorn:
   `THREAT_INGEST_TOKEN=<64+ random characters>`
   Without it, ingest answers 503 and the feed shows "SYSTEM SECURE".
2. Optional tuning in `.env`: `THREAT_RETENTION_DAYS` (30), `THREAT_MAX_ROWS` (50000),
   `THREAT_INGEST_RATE_LIMIT` (120 requests per minute per address).

## Pushing events (SENTINEL_EDGE or a log shipper)
`POST https://jays-network.com/api/threats/ingest/` with `Authorization: Bearer <token>` and JSON,
either one event or `{"events": [...]}` (up to 50, body up to 32 KB):

```json
{"ip": "203.0.113.77", "country": "US", "kind": "ENV_SCAN", "path": "/.env", "action": "BLOCKED_444"}
```

- `ip`: the raw address is masked on arrival (`203.0.113.x`) and never stored or logged.
- `kind`: A-Z, 0-9, `_`, 2-24 characters. `action`: BLOCKED, BLOCKED_444, DROPPED, BANNED, CHALLENGED.
- `time` (optional, ISO 8601): accepted only within the last 24 hours, otherwise "now" is used.
- Replies: 201 accepted, 400 invalid, 401 bad token, 413 too large, 429 rate limited, 503 disabled.

Python example for the place where SENTINEL_EDGE terminates a connection:

```python
import os, requests

def report(ip, country, kind, path):
    try:
        requests.post(
            "https://jays-network.com/api/threats/ingest/",
            json={"ip": ip, "country": country, "kind": kind, "path": path, "action": "BLOCKED_444"},
            headers={"Authorization": "Bearer " + os.environ["THREAT_INGEST_TOKEN"]},
            timeout=3,
        )
    except requests.RequestException:
        pass  # never let reporting break the blocker
```

If it is easier to ship from logs, a small cron or `tail -F` script that reads the nginx
`444` lines and posts them in batches works the same way.

## Retention
Ingest prunes at most once an hour (older than `THREAT_RETENTION_DAYS`, then anything beyond
`THREAT_MAX_ROWS`). You can also run `python manage.py prune_threats` by hand or from cron.

## Notes
- The rate limiter uses Django's local-memory cache, so each gunicorn worker counts separately.
  That is fine for a shared-secret endpoint; use a shared cache if you need strict limits.
- Clients are identified by `CF-Connecting-IP` when present (Cloudflare tunnel), else the socket address.
