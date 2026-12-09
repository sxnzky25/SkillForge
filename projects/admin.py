from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "category", "status", "priority", "progress")
    list_filter = ("category", "status", "priority")
    search_fields = ("name", "user__username")
