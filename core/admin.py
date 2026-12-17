from django.contrib import admin

from .models import (
    Certification, LabNode, LabService, LabStorage, Project, ThreatEvent, ProficiencyBar, Skill, SkillCategory,
)

admin.site.site_header = "JAY'S NETWORK // CONTROL"
admin.site.site_title = "Jay's Network admin"


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "tone", "year", "featured", "is_published", "order")
    list_editable = ("status", "featured", "is_published", "order")
    list_filter = ("is_published", "featured", "tone")
    search_fields = ("title", "summary", "tech")


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("title", "issuer", "level", "issued_on", "is_verified", "is_published", "order")
    list_editable = ("is_verified", "is_published", "order")
    list_filter = ("is_published", "is_verified", "issuer")
    search_fields = ("title", "issuer", "credential_id")


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 3
    fields = ("name", "icon", "order", "is_published")


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "is_published")
    list_editable = ("order", "is_published")
    inlines = [SkillInline]


@admin.register(ProficiencyBar)
class ProficiencyBarAdmin(admin.ModelAdmin):
    list_display = ("label", "percent", "order", "is_published")
    list_editable = ("percent", "order", "is_published")


@admin.register(LabNode)
class LabNodeAdmin(admin.ModelAdmin):
    list_display = ("name", "cpu", "mem", "order", "is_published")
    list_editable = ("cpu", "mem", "order", "is_published")


@admin.register(LabService)
class LabServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "order", "is_published")
    list_editable = ("status", "order", "is_published")


@admin.register(LabStorage)
class LabStorageAdmin(admin.ModelAdmin):
    list_display = ("volume", "total", "status", "is_published")


@admin.register(ThreatEvent)
class ThreatEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "action", "kind", "ip_masked", "country", "path", "source")
    list_filter = ("action", "kind", "source")
    date_hierarchy = "created_at"
