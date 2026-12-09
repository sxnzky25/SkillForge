from django.conf import settings
from django.db import models
from django.utils import timezone


class LearningResource(models.Model):
    class ResourceType(models.TextChoices):
        VIDEO = "video", "YouTube Video"
        COURSE = "course", "Online Course"
        DOCUMENTATION = "documentation", "Documentation"
        ARTICLE = "article", "Article"
        WEBSITE = "website", "Website"
        REPOSITORY = "repository", "GitHub Repository"
        TUTORIAL = "tutorial", "Tutorial"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        SAVED = "saved", "Saved"
        LEARNING = "learning", "Currently Learning"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_resources",
    )
    title = models.CharField(max_length=200)
    url = models.URLField()
    resource_type = models.CharField(
        max_length=20,
        choices=ResourceType.choices,
        default=ResourceType.OTHER,
    )
    category = models.CharField(max_length=100, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SAVED,
    )
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    date_added = models.DateTimeField(auto_now_add=True)
    date_completed = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-date_added"]
        indexes = [
            models.Index(fields=["user", "status"], name="resource_user_status_idx"),
            models.Index(fields=["user", "resource_type"], name="resource_user_type_idx"),
        ]

    def save(self, *args, **kwargs):
        if self.status == self.Status.COMPLETED:
            self.date_completed = self.date_completed or timezone.localdate()
        else:
            self.date_completed = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
