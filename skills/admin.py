from django.contrib import admin

from .models import Skill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "category", "proficiency", "progress")
    list_filter = ("category", "proficiency")
    search_fields = ("name", "user__username")
