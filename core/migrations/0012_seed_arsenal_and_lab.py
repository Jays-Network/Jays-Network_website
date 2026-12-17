from django.db import migrations

ARSENAL = [
    ("BACKEND_OPS", [
        ("Python", "devicon-python-plain colored"),
        ("C#", "devicon-csharp-plain colored"),
        ("Kotlin", "devicon-kotlin-plain colored"),
        ("PostgreSQL", "devicon-postgresql-plain colored"),
    ]),
    ("FRONTEND_UPLINK", [
        ("TypeScript", "devicon-typescript-plain colored"),
        ("JavaScript", "devicon-javascript-plain colored"),
        ("HTML5", "devicon-html5-plain colored"),
        ("CSS3", "devicon-css3-plain colored"),
    ]),
    ("INFRASTRUCTURE", [
        ("Debian", "devicon-debian-plain colored"),
        ("YAML", "devicon-yaml-plain colored"),
        ("Networking", "fas fa-network-wired accent"),
        ("Proxmox", "fas fa-server gold"),
    ]),
]
BARS = [("PYTHON / AUTOMATION", 90), ("LINUX / SERVER ADMIN", 85), ("NETWORK SECURITY", 75)]
NODES = [("PROXMOX_MAC", 7, 73), ("PROXMOX_ACER", 2, 75)]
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
