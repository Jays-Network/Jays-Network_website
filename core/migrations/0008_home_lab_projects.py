"""Add the home lab deployments Jay approved (2026-12-17). Generic descriptions only:
no IPs, hostnames or credentials. Entries are only created if the title is missing."""
from django.db import migrations

GROUP = "Home lab deployments"

PROJECTS = [
    dict(title="HOME_ASSISTANT", status="ONLINE", tone="green", icon="fas fa-home", year=2026,
         summary="Home Assistant OS running as a virtual machine in the lab, tying smart-home devices and "
                 "automations together in one place.",
         tech="Home Assistant, Proxmox, Automation, IoT", order=80),
    dict(title="WINDOWS_DEV_SERVER", status="ONLINE", tone="cyan", icon="fab fa-windows", year=2026,
         summary="A high-spec Windows 11 virtual machine used as a dedicated development and build workstation.",
         tech="Windows 11, Proxmox, Virtualization", order=90),
    dict(title="DOCKER_HOST", status="ONLINE", tone="purple", icon="fab fa-docker", year=2026,
         summary="Lightweight container host that runs the lab's self-hosted services.",
         tech="Docker, Linux, Proxmox LXC", order=100),
    dict(title="LOCAL_LLM_SERVER", status="ONLINE", tone="gold", icon="fas fa-brain", year=2026,
         summary="Self-hosted language-model server on its own lab node, for private AI experiments and tooling.",
         tech="Local LLMs, Linux, Proxmox LXC", order=110),
]


def add(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    for p in PROJECTS:
        if not Project.objects.filter(title=p["title"]).exists():
            Project.objects.create(group=GROUP, is_published=True, featured=False, **p)


class Migration(migrations.Migration):
    dependencies = [("core", "0007_project_group")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
