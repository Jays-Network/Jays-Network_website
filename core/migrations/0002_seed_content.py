"""Seed the projects and certifications that used to be hard-coded in the templates."""
import datetime

from django.db import migrations

PROJECTS = [
    dict(title="SENTINEL_EDGE", status="ACTIVE", tone="red", icon="fas fa-shield-alt", year=2026, featured=True,
         summary="Active defense middleware hosted on Proxmox. Intercepts malicious bot traffic scanning for "
                 "vulnerabilities (ENV/PHP) and forcibly terminates connections (HTTP 444).",
         tech="Python, FastAPI, Supabase, Ubuntu, Cybersecurity"),
    dict(title="HOMELAB_ORCHESTRATION", status="ONLINE", tone="cyan", icon="fas fa-server", year=2026, featured=True,
         summary="Centralized infrastructure management monitoring Proxmox nodes (Mac/Acer), Docker containers, "
                 "Nginx Proxy Manager, and media services (Jellyfin/Komga).",
         tech="Proxmox, Docker, Linux, Nginx, Networking"),
    dict(title="SMARTSHEET_TELEGRAM_BOT", status="OPERATIONAL", tone="gold", icon="fas fa-robot", year=2025, featured=True,
         summary="Advanced ETL pipeline script. Analyzes live data via Smartsheet API, filters based on complex "
                 "criteria, and dispatches real-time alerts to Telegram.",
         tech="Python, Smartsheet API, Telegram API, Automation"),
    dict(title="JAYS_NETWORK_V2", status="DEPLOYED", tone="purple", icon="fas fa-globe-africa", year=2026, featured=True,
         summary="This site. A cyberpunk command center built on Django, with a WebGL globe, live threat "
                 "telemetry from Supabase and a Telegram contact uplink.",
         tech="Django, Python, Three.js, GSAP",
         repo_url="https://github.com/Jays-Network/Jays-Network_website", live_url="https://jays-network.com"),
]

CERTS = [
    dict(title="C# (C Sharp) Certification", issuer="Programming Hub / Google", icon="fas fa-certificate",
         issued_on=datetime.date(2026, 1, 1), credential_id="b7270d431c7f5f5"),
    dict(title="Python Automation Specialist", issuer="Institute of Code", icon="fab fa-python",
         issued_on=datetime.date(2025, 12, 1)),
    dict(title="Network Security Associate", issuer="Cyber Defense Alliance", icon="fas fa-shield-alt",
         issued_on=datetime.date(2025, 11, 1)),
    dict(title="System Administration (L1)", issuer="Linux Foundation", icon="fab fa-linux",
         issued_on=datetime.date(2025, 10, 1)),
]


def seed(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    Certification = apps.get_model("core", "Certification")
    if not Project.objects.exists():
        for i, p in enumerate(PROJECTS):
            Project.objects.create(order=i * 10, **p)
    if not Certification.objects.exists():
        for i, c in enumerate(CERTS):
            Certification.objects.create(order=i * 10, **c)


class Migration(migrations.Migration):
    dependencies = [("core", "0001_projects_certifications")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
