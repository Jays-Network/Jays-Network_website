from django.db import models


class Tone(models.TextChoices):
    CYAN = "cyan", "Cyan"
    PURPLE = "purple", "Purple"
    RED = "red", "Red"
    GOLD = "gold", "Gold"
    GREEN = "green", "Green"


class Project(models.Model):
    """A portfolio project, editable from the Django admin."""

    title = models.CharField(max_length=80, help_text="Shown in caps, e.g. SENTINEL_EDGE")
    status = models.CharField(max_length=30, default="ONLINE", help_text="e.g. ACTIVE, ONLINE, DEPLOYED")
    tone = models.CharField(max_length=10, choices=Tone.choices, default=Tone.CYAN,
                            help_text="Accent colour for the card and its hover preview")
    icon = models.CharField(max_length=60, default="fas fa-terminal",
                            help_text="Font Awesome classes, e.g. 'fas fa-shield-alt'")
    summary = models.TextField(help_text="One or two sentences")
    tech = models.CharField(max_length=300, blank=True,
                            help_text="Comma separated, e.g. 'Python, Supabase, Ubuntu'")
    group = models.CharField(max_length=60, blank=True,
                             help_text="Optional section heading, e.g. 'Home lab deployments'. Leave empty for the main list")
    repo_url = models.URLField(blank=True, help_text="Leave empty for private or classified work")
    live_url = models.URLField(blank=True)
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers come first")
    is_published = models.BooleanField(default=True)
    featured = models.BooleanField(default=False, help_text="Also show on the home page")

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    @property
    def tech_list(self):
        return [t.strip() for t in self.tech.split(",") if t.strip()]


class Certification(models.Model):
    """A credential shown on the Credentials page."""

    title = models.CharField(max_length=120)
    issuer = models.CharField(max_length=120)
    icon = models.CharField(max_length=60, default="fas fa-certificate",
                            help_text="Font Awesome classes, e.g. 'fab fa-python'")
    issued_on = models.DateField(null=True, blank=True)
    credential_id = models.CharField(max_length=120, blank=True)
    level = models.CharField(max_length=30, blank=True, help_text="e.g. Completion, Excellence")
    image = models.CharField(max_length=80, blank=True,
                             help_text="Slug of the protected certificate image (served privately), e.g. 'python'")
    verify_url = models.URLField(blank=True, help_text="Link to the certificate or verification page")
    is_verified = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0, help_text="Lower numbers come first")
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "-issued_on", "id"]

    def __str__(self):
        return f"{self.title} ({self.issuer})"
