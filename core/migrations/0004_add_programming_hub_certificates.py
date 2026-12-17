"""Add Jay's 8 Programming Hub certificates (verified against the certificate images).

Idempotent: matches on credential_id, so re-running or editing in the admin is safe.
The three old placeholder entries (no credential ID) are removed at Jay's request.
System Administration) are removed at Jay's request.
"""
import datetime

from django.db import migrations

ISSUER = "Programming Hub / Google Developers Launchpad"
D = datetime.date

CERTS = [
    # order, title, icon, date, credential id, level, image
    (1, "TypeScript Certification", "devicon-typescript-plain", D(2026, 10, 13), "2e1ab77c5700d65", "Completion", "typescript"),
    (2, "JavaScript Certification", "devicon-javascript-plain", D(2026, 10, 13), "99d0e22fe681e9e", "Completion", "javascript"),
    (3, "PostgreSQL Certification", "devicon-postgresql-plain", D(2026, 10, 13), "25b42086434d103", "Completion", "postgresql"),
    (4, "C# (C Sharp) Certification", "devicon-csharp-plain", D(2026, 1, 13), "b7270d431c7f5f5", "Completion", "csharp"),
    (5, "HTML Certification", "devicon-html5-plain", D(2026, 10, 12), "51cbc3aaefcb50e", "Excellence", "html"),
    (6, "Python 3 Certification", "devicon-python-plain", D(2026, 10, 12), "ff4e889ad423a1c", "Completion", "python-3"),
    (7, "CSS Certification", "devicon-css3-plain", D(2026, 10, 12), "b381da43e1549cf", "Completion", "css"),
    (8, "Python Certification", "devicon-python-plain", D(2026, 10, 12), "8d9adfa4135a3e4", "Excellence", "python"),
]

PLACEHOLDERS = ["Python Automation Specialist", "Network Security Associate", "System Administration (L1)"]


def add(apps, schema_editor):
    Certification = apps.get_model("core", "Certification")
    for order, title, icon, date, cid, level, img in CERTS:
        Certification.objects.update_or_create(
            credential_id=cid,
            defaults=dict(title=title, issuer=ISSUER, icon=icon, issued_on=date, level=level,
                          image=f"core/certs/{img}.jpg", is_verified=True, is_published=True, order=order),
        )
    # Jay asked for the old placeholder entries to be removed (2026-12-17).
    for title in PLACEHOLDERS:
        Certification.objects.filter(title=title, credential_id="").delete()


class Migration(migrations.Migration):
    dependencies = [("core", "0003_certificate_image_level")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
