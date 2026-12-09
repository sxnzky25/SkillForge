from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class LearningActivity(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="learning_activities",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    activity_date = models.DateField()
    duration_minutes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    related_skill = models.ForeignKey(
        "skills.Skill",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
    )
    related_project = models.ForeignKey(
        "projects.Project",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-activity_date", "-created_at"]
        indexes = [
            models.Index(fields=["user", "activity_date"], name="activity_user_date_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_minutes__gt=0),
                name="activity_duration_must_be_positive",
            ),
        ]

    def clean(self):
        super().clean()
        if self.user_id and self.related_skill_id and self.related_skill.user_id != self.user_id:
            raise ValidationError({"related_skill": "Select one of your own skills."})
        if (
            self.user_id
            and self.related_project_id
            and self.related_project.user_id != self.user_id
        ):
            raise ValidationError(
                {"related_project": "Select one of your own projects."}
            )

    def __str__(self):
        return self.title
