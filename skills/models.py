from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Skill(models.Model):
    class Category(models.TextChoices):
        PROGRAMMING = "programming", "Programming Languages"
        WEB = "web", "Web Development"
        FRONTEND = "frontend", "Frontend Development"
        BACKEND = "backend", "Backend Development"
        DATABASE = "database", "Database Management"
        NETWORKING = "networking", "Networking"
        TOOLS = "tools", "Software Development Tools"
        VERSION_CONTROL = "version_control", "Version Control"
        OTHER = "other", "Other"

    class Proficiency(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        NOVICE = "novice", "Novice"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        EXPERT = "expert", "Expert"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="skills",
    )
    name = models.CharField(max_length=100)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER,
    )
    proficiency = models.CharField(
        max_length=20,
        choices=Proficiency.choices,
        default=Proficiency.BEGINNER,
    )
    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    date_started = models.DateField(null=True, blank=True)
    last_practiced = models.DateField(null=True, blank=True)
    related_project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="skills",
    )
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["user", "category"], name="skill_user_category_idx"),
            models.Index(fields=["user", "proficiency"], name="skill_user_level_idx"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "name"],
                name="unique_skill_name_per_user",
            ),
            models.CheckConstraint(
                condition=models.Q(progress__gte=0) & models.Q(progress__lte=100),
                name="skill_progress_between_0_100",
            ),
        ]

    def clean(self):
        super().clean()
        if (
            self.related_project_id
            and self.user_id
            and self.related_project.user_id != self.user_id
        ):
            raise ValidationError(
                {"related_project": "Select one of your own projects."}
            )

    def __str__(self):
        return self.name
