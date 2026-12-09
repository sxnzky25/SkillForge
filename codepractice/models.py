from django.db import models


class PracticeProblem(models.Model):
    class Language(models.TextChoices):
        CPP = "cpp", "C++"
        JAVASCRIPT = "javascript", "JavaScript"
        PYTHON = "python", "Python"

    title = models.CharField(max_length=150)
    instructions = models.TextField()
    language = models.CharField(max_length=20, choices=Language.choices)
    starter_code = models.TextField(blank=True)
    expected_answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["language", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["title", "language"],
                name="unique_practice_problem_per_language",
            )
        ]

    def __str__(self):
        return f"{self.title} ({self.get_language_display()})"
