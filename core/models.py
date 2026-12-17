from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator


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


class SkillCategory(models.Model):
    """A row in the home page "System Arsenal" panel, e.g. BACKEND_OPS."""

    name = models.CharField(max_length=40, help_text="Shown in capitals with underscores, e.g. BACKEND_OPS.")
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "skill category"
        verbose_name_plural = "skill categories"

    def __str__(self):
        return self.name


class Skill(models.Model):
    """One chip inside a category."""

    category = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name="skills")
    name = models.CharField(max_length=40)
    icon = models.CharField(
        max_length=80,
        blank=True,
        help_text="Icon classes, e.g. 'devicon-python-plain colored' (devicon.dev) or 'fas fa-server gold' (Font Awesome).",
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.category} / {self.name}"


class ProficiencyBar(models.Model):
    """A bar in the home page "Proficiency telemetry" panel."""

    label = models.CharField(max_length=60, help_text="Shown in capitals, e.g. PYTHON / AUTOMATION.")
    percent = models.PositiveSmallIntegerField(
        default=50,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.label} ({self.percent}%)"


class LabNode(models.Model):
    """A node card in the home page lab dashboard. Figures are illustrative, not live."""

    name = models.CharField(max_length=40, help_text="Shown after 'NODE //', e.g. PROXMOX_MAC.")
    cpu = models.PositiveSmallIntegerField(default=5, validators=[MaxValueValidator(100)])
    mem = models.PositiveSmallIntegerField(default=50, validators=[MaxValueValidator(100)])
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class LabService(models.Model):
    """A line in the SERVICES card of the lab dashboard."""

    name = models.CharField(max_length=40, help_text="e.g. HOME_ASSISTANT.")
    status = models.CharField(max_length=20, default="ONLINE", help_text="e.g. ONLINE, STREAMING, PROTECTED.")
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.name} [{self.status}]"


class LabStorage(models.Model):
    """The STORAGE card of the lab dashboard (use one entry)."""

    total = models.CharField(max_length=20, default="14.2 TB")
    volume = models.CharField(max_length=40, default="NAS_VOL_1")
    status = models.CharField(max_length=20, default="[ZFS_OK]")
    is_published = models.BooleanField(default=True)

    class Meta:
        verbose_name = "lab storage"
        verbose_name_plural = "lab storage"

    def __str__(self):
        return f"{self.volume} {self.total}"


class ThreatEvent(models.Model):
    """A blocked request shown in the public LIVE_THREAT_FEED.

    Only a masked address is ever stored: the last IPv4 octet (or the tail of an IPv6 address)
    is replaced at ingest time, so the raw address never reaches the database or the page.
    """

    created_at = models.DateTimeField(db_index=True)
    source = models.CharField(max_length=24, default="sentinel_edge")
    kind = models.CharField(max_length=24, default="SCAN", help_text="e.g. ENV_SCAN, PHP_PROBE.")
    action = models.CharField(max_length=16, default="BLOCKED")
    path = models.CharField(max_length=120, blank=True)
    ip_masked = models.CharField(max_length=40, default="unknown")
    country = models.CharField(max_length=2, default="??")

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M:%S} {self.action} {self.ip_masked}"
