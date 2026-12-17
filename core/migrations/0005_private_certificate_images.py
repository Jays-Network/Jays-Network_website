"""Certificate images are now private: `image` holds a slug, not a static path."""
from django.db import migrations, models


def to_slug(apps, schema_editor):
    Certification = apps.get_model("core", "Certification")
    for c in Certification.objects.exclude(image=""):
        c.image = c.image.rsplit("/", 1)[-1].rsplit(".", 1)[0]
        c.save(update_fields=["image"])


class Migration(migrations.Migration):
    dependencies = [("core", "0004_add_programming_hub_certificates")]
    operations = [
        migrations.AlterField("certification", "image", models.CharField(
            max_length=80, blank=True,
            help_text="Slug of the protected certificate image (served privately), e.g. 'python'")),
        migrations.RunPython(to_slug, migrations.RunPython.noop),
    ]
