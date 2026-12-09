from django import forms
from django.utils import timezone

from projects.models import Project
from skills.models import Skill

from .models import LearningActivity


class LearningActivityForm(forms.ModelForm):
    class Meta:
        model = LearningActivity
        fields = (
            "title",
            "description",
            "activity_date",
            "duration_minutes",
            "related_skill",
            "related_project",
            "notes",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "activity_date": forms.DateInput(attrs={"type": "date"}),
            "duration_minutes": forms.NumberInput(attrs={"min": 1}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["activity_date"].initial = timezone.localdate()
        self.fields["related_skill"].queryset = Skill.objects.none()
        self.fields["related_project"].queryset = Project.objects.none()
        if user is not None:
            self.fields["related_skill"].queryset = Skill.objects.filter(user=user)
            self.fields["related_project"].queryset = Project.objects.filter(user=user)
