# Jay's Network website

Django 6 site for jays-network.com: a cyberpunk command center with a WebGL globe, live threat feed, and projects/credentials managed in the admin.

## Run locally
```bash
python -m venv venv && . venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill it in
DJANGO_DEBUG=1 python manage.py migrate
DJANGO_DEBUG=1 python manage.py createsuperuser
DJANGO_DEBUG=1 python manage.py runserver
```

## Environment (`.env`)
| Key | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Session/CSRF signing. Required: the site refuses to start without it (only `DJANGO_DEBUG=1` and `manage.py test` get a throwaway key). |
| `DJANGO_DEBUG` | `1` only on a dev machine. Defaults to off. |
| `THREAT_INGEST_TOKEN` | Shared secret for `POST /api/threats/ingest/`. Unset disables ingest. See `docs/threat-feed.md`. |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Contact form delivery (sent with `parse_mode=HTML`, user text escaped). |

## Content
Projects and credentials live in the database. Edit them at `/admin/` (Projects, Certifications). Initial entries are created by migration `0002_seed_content`.

## Front-end
No build step is needed to run the site. GSAP, ScrollTrigger, SplitText and Lenis are vendored in `core/static/core/vendor/`. The globe is bundled from `frontend/globe.js` (three.js) into `core/static/core/js/globe.min.js`; rebuild only if you change it:
```bash
cd frontend && npm install && npm run build
```
Static files get hashed names via WhiteNoise's manifest storage, so no manual `?v=` cache busting. Run `collectstatic` on deploy.

## Threat feed
The live feed is local: events are stored in the site database and served from `/api/threats/recent/`. Setup, ingest format and retention are in `docs/threat-feed.md`.
