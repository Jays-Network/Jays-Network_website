from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("core", "0006_add_projects_page_entries")]
    operations = [
        migrations.AddField(
            model_name="project",
            name="group",
            field=models.CharField(blank=True, max_length=60,
                                   help_text="Optional section heading, e.g. 'Home lab deployments'. Leave empty for the main list"),
        ),
    ]
