from django.contrib import admin

from .models import LearningActivity


@admin.register(LearningActivity)
class LearningActivityAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "activity_date", "duration_minutes")
    list_filter = ("activity_date",)
    search_fields = ("title", "user__username")
