from django.db import migrations

ARSENAL = [
    ("BACKEND_OPS", [
        ("Python", "devicon-python-plain colored"),
        ("Django", "devicon-django-plain"),
        ("FastAPI", "devicon-fastapi-plain colored"),
        ("Flask", "devicon-flask-original"),
        ("C#", "devicon-csharp-plain colored"),
        ("PostgreSQL", "devicon-postgresql-plain colored"),
        ("Supabase", "devicon-supabase-plain colored"),
    ]),
    ("FRONTEND_UPLINK", [
        ("TypeScript", "devicon-typescript-plain colored"),
        ("JavaScript", "devicon-javascript-plain colored"),
        ("HTML5", "devicon-html5-plain colored"),
        ("CSS3", "devicon-css3-plain colored"),
        ("Three.js", "devicon-threejs-original"),
        ("GSAP", "fas fa-bolt gold"),
    ]),
    ("INFRASTRUCTURE", [
        ("Proxmox", "fas fa-server gold"),
        ("Debian", "devicon-debian-plain colored"),
        ("Ubuntu", "devicon-ubuntu-plain colored"),
        ("Docker", "devicon-docker-plain colored"),
        ("Nginx", "devicon-nginx-original colored"),
        ("Networking", "fas fa-network-wired accent"),
        ("YAML", "devicon-yaml-plain colored"),
    ]),
    ("HOME_LAB", [
        ("Home Assistant", "fas fa-house-signal accent"),
        ("Jellyfin", "fas fa-film accent"),
        ("OpenMediaVault", "fas fa-hdd gold"),
        ("MediaMTX", "fas fa-video accent"),
        ("Local LLMs", "fas fa-brain accent"),
    ]),
    ("AUTOMATION", [
        ("Smartsheet API", "fas fa-table accent"),
        ("Telegram Bot API", "fab fa-telegram accent"),
        ("FFmpeg", "fas fa-photo-film accent"),
        ("Git / GitHub", "devicon-github-original"),
    ]),
]
BARS = [("PYTHON / AUTOMATION", 90), ("LINUX / SERVER ADMIN", 85), ("NETWORK SECURITY", 75)]
NODES = [
    ("ORION_CORE", 7, 73), ("NYX_GATE", 12, 64), ("AEGIS_PRIME", 3, 75),
    ("HELIX_VAULT", 18, 81), ("VANTA_EDGE", 5, 58), ("CIPHER_FORGE", 4, 69),
]
SERVICES = [("NGINX_PROXY", "ONLINE"), ("HOME_ASSISTANT", "ONLINE"), ("JELLYFIN_MEDIA", "STREAMING"), ("PI_HOLE_DNS", "PROTECTED")]


def seed(apps, schema_editor):
    SkillCategory = apps.get_model("core", "SkillCategory")
    Skill = apps.get_model("core", "Skill")
    Bar = apps.get_model("core", "ProficiencyBar")
    Node = apps.get_model("core", "LabNode")
    Service = apps.get_model("core", "LabService")
    Storage = apps.get_model("core", "LabStorage")
    if not SkillCategory.objects.exists():
        for i, (name, skills) in enumerate(ARSENAL):
            cat = SkillCategory.objects.create(name=name, order=i)
            for j, (sname, icon) in enumerate(skills):
                Skill.objects.create(category=cat, name=sname, icon=icon, order=j)
    if not Bar.objects.exists():
        for i, (label, pct) in enumerate(BARS):
            Bar.objects.create(label=label, percent=pct, order=i)
    if not Node.objects.exists():
        for i, (name, cpu, mem) in enumerate(NODES):
            Node.objects.create(name=name, cpu=cpu, mem=mem, order=i)
    if not Service.objects.exists():
        for i, (name, status) in enumerate(SERVICES):
            Service.objects.create(name=name, status=status, order=i)
    if not Storage.objects.exists():
        Storage.objects.create()


class Migration(migrations.Migration):
    dependencies = [("core", "0011_skills_arsenal_and_lab")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
