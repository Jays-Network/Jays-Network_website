"""Add the guides and tools Jay approved for the Projects page (2026-12-17).

Idempotent: an entry is only created if its title is missing, so admin edits are never overwritten.
Only public repositories are listed here.
"""
from django.db import migrations

GH = "https://github.com/Jays-Network/"

PROJECTS = [
    dict(title="CLAUDE_SKILL_PROMPT_ROUTER", status="PUBLISHED", tone="purple", icon="fas fa-route", year=2026,
         summary="A Claude skill that routes each prompt to the cheapest model tier that can handle it (Free, Haiku, "
                 "Sonnet or Opus), using Claude Projects memory to route one tier lower and cut wasted usage.",
         tech="Claude Skills, Prompt Engineering, Markdown", repo_url=GH + "claude-prompt-router", order=40),
    dict(title="RTMP_TO_RTSP_CONVERTER", status="TOOL", tone="cyan", icon="fas fa-video", year=2025,
         summary="Windows app that converts several RTMP streams to local RTSP streams in real time, with a "
                 "dark web dashboard, per-stream start/stop and live status.",
         tech="Python, Flask, FFmpeg, MediaMTX, Socket.IO", repo_url=GH + "Multi-Stream-RTMP-to-RTSP-Converter", order=50),
    dict(title="GUIDE_MEDIAMTX_RTMP_RTSP", status="GUIDE", tone="gold", icon="fas fa-book", year=2025,
         summary="Secured step-by-step guide to ingesting RTMP video with MediaMTX and serving it as local RTSP "
                 "without transcoding, including publish authentication and firewall setup.",
         tech="MediaMTX, RTMP, RTSP, Networking", repo_url=GH + "MediaMTX-RTMP-Ingress-to-Local-RTSP-Egress-Guide-Secured-", order=60),
    dict(title="GUIDE_OMV_JELLYFIN_PROXMOX", status="GUIDE", tone="green", icon="fas fa-hdd", year=2025,
         summary="Walkthrough for passing an external drive through Proxmox to an OpenMediaVault VM and sharing "
                 "it with a Jellyfin container for a media library.",
         tech="Proxmox, OpenMediaVault, Jellyfin, Linux",
         repo_url=GH + "Connecting-an-External-Drive-to-OpenMediaVault-and-Jellyfin-on-Proxmox", order=70),
]


def add(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    for p in PROJECTS:
        if not Project.objects.filter(title=p["title"]).exists():
            Project.objects.create(is_published=True, featured=False, **p)


class Migration(migrations.Migration):
    dependencies = [("core", "0005_private_certificate_images")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
