from django.contrib import admin

from .models import Certification, Project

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
