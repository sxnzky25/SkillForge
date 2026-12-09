from django import forms

from projects.models import Project

from .models import Skill


class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = (
            "name",
            "category",
            "proficiency",
            "progress",
            "date_started",
            "last_practiced",
            "related_project",
            "description",
            "notes",
        )
        widgets = {
            "date_started": forms.DateInput(attrs={"type": "date"}),
            "last_practiced": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["related_project"].queryset = Project.objects.none()
        if user is not None:
            self.fields["related_project"].queryset = Project.objects.filter(user=user)

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        user = self.instance.user
        duplicates = Skill.objects.filter(user=user, name__iexact=name)
        if self.instance.pk:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if user and duplicates.exists():
            raise forms.ValidationError("You are already tracking this skill.")
        return name
