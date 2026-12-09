from django.contrib import admin

from .models import LearningResource


@admin.register(LearningResource)
class LearningResourceAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "resource_type", "status", "date_added")
    list_filter = ("resource_type", "status")
    search_fields = ("title", "category", "user__username")
