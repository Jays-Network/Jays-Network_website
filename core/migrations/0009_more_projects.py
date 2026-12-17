"""Add the further projects Jay approved from his Claude project list (2026-12-17).

Only names were available, so descriptions are deliberately short and neutral: Jay should review the wording.
Entries are only created if the title is missing, so admin edits are never overwritten.
"""
from django.db import migrations

HL = "Home lab deployments"
AU = "Automation & integrations"
HW = "Hardware & IoT"
AI = "AI & other"

# (group, order, title, tone, icon, summary, tech)
ROWS = [
    (HL, 120, "ARRSTACK", "gold", "fas fa-layer-group",
     "The *arr suite of media automation tools, self-hosted in the lab.", "Sonarr, Radarr, Docker"),
    (HL, 122, "JELLYFIN", "cyan", "fas fa-film",
     "Jellyfin media server, self-hosted in the lab.", "Jellyfin, Linux"),
    (HL, 124, "NAS", "green", "fas fa-hdd",
     "Network-attached storage for the lab's media and files.", "NAS, Storage, Linux"),
    (HL, 130, "ZAMMAD_HELPDESK", "cyan", "fas fa-headset",
     "Zammad helpdesk and ticketing system, self-hosted in the lab.", "Zammad, Linux"),
    (HL, 140, "NETBOX_LAB", "purple", "fas fa-network-wired",
     "NetBox lab for documenting and managing network infrastructure.", "NetBox, Networking"),
    (HL, 150, "HOMEPAGE_DASHBOARD", "green", "fas fa-th-large",
     "Homepage dashboard that gives the lab's services a single start page.", "Homepage, Docker"),
    (HL, 160, "KDE_SETUP", "cyan", "fas fa-desktop",
     "KDE desktop setup and configuration.", "KDE, Linux"),
    (HL, 170, "SCRIPTING_SERVER", "gold", "fas fa-terminal",
     "Server dedicated to running and testing scripts and scheduled jobs.", "Linux, Scripting"),
    (HL, 180, "PROXMOX_MANAGEMENT", "purple", "fas fa-cubes",
     "Management of the lab's Proxmox cluster: virtual machines, containers and storage.",
     "Proxmox, Virtualization, Linux"),
    (AU, 200, "DOCUMENT_PROCESSING", "cyan", "fas fa-file-alt",
     "Automation for processing documents.", "Automation, Python"),
    (AU, 210, "REPORT_PROCESSING", "purple", "fas fa-chart-bar",
     "Automation for generating and processing reports.", "Automation, Python"),
    (AU, 220, "AUTOMATION_SCRIPTS", "gold", "fas fa-cogs",
     "A collection of everyday automation scripts.", "Automation, Scripting"),
    (HW, 300, "RUVIEW", "green", "fas fa-eye",
     "RuView project.", "RuView"),
    (HW, 305, "ESP32", "cyan", "fas fa-microchip",
     "ESP32 microcontroller projects.", "ESP32, IoT"),
    (HW, 310, "BOOM_GATE_ACCESS_CONTROL", "red", "fas fa-door-open",
     "Access control for a boom gate.", "IoT, Access Control"),
    (HW, 320, "ATAK", "green", "fas fa-map-marked-alt",
     "ATAK (Android Team Awareness Kit) setup and experiments.", "ATAK, Android"),
    (HW, 330, "DASHBORED", "cyan", "fas fa-tachometer-alt",
     "Dashbored dashboard project.", "Dashboards"),
    (AI, 400, "JARVIS_AGENTIC_AI", "purple", "fas fa-robot",
     "Jarvis, an agentic AI assistant project.", "AI Agents, LLMs"),
    (AI, 410, "CORE_JARVIS", "cyan", "fas fa-brain",
     "Core components of the Jarvis AI assistant.", "AI Agents, LLMs"),
    (AI, 430, "BUSINESS_EVOLUTION", "green", "fas fa-chart-line",
     "Business Evolution project.", "Business"),
    (AI, 440, "GUITAR_AMP", "red", "fas fa-guitar",
     "Guitar amp project.", "Electronics, Audio"),
]


def add(apps, schema_editor):
    Project = apps.get_model("core", "Project")
    for group, order, title, tone, icon, summary, tech in ROWS:
        if not Project.objects.filter(title=title).exists():
            Project.objects.create(group=group, order=order, title=title, status="PROJECT", tone=tone, icon=icon,
                                   summary=summary, tech=tech, is_published=True, featured=False)


class Migration(migrations.Migration):
    dependencies = [("core", "0008_home_lab_projects")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
