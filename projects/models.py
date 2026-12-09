from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


class Project(models.Model):
    class Category(models.TextChoices):
        WEB = "web", "Web Development"
        PYTHON = "python", "Python Programming"
        DJANGO = "django", "Django Development"
        JAVA = "java", "Java Programming"
        DATABASE = "database", "Database Projects"
        NETWORKING = "networking", "Networking"
        SCHOOL = "school", "School Projects"
        PERSONAL = "personal", "Personal Projects"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        NOT_STARTED = "not_started", "Not Started"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        ON_HOLD = "on_hold", "On Hold"

    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER,
    )
    tech_stack = models.CharField(max_length=300, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NOT_STARTED,
    )
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    progress = models.PositiveSmallIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    start_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    completion_date = models.DateField(null=True, blank=True)
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["user", "status"], name="project_user_status_idx"),
            models.Index(fields=["user", "name"], name="project_user_name_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(progress__gte=0) & Q(progress__lte=100),
                name="project_progress_between_0_100",
            ),
            models.CheckConstraint(
                condition=~Q(status="completed") | Q(progress=100),
                name="completed_project_has_full_progress",
            ),
        ]

    def clean(self):
        super().clean()
        if self.start_date and self.due_date and self.due_date < self.start_date:
            raise ValidationError({"due_date": "Due date cannot be before the start date."})
        if self.status == self.Status.COMPLETED:
            self.progress = 100
            self.completion_date = self.completion_date or timezone.localdate()
        else:
            self.completion_date = None

    def save(self, *args, **kwargs):
        if self.status == self.Status.COMPLETED:
            self.progress = 100
            self.completion_date = self.completion_date or timezone.localdate()
        else:
            self.completion_date = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
