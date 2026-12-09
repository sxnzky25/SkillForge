from django import forms

from .models import LearningResource


class LearningResourceForm(forms.ModelForm):
    class Meta:
        model = LearningResource
        fields = (
            "title",
            "url",
            "resource_type",
            "category",
            "status",
            "description",
            "notes",
        )
        widgets = {
            "url": forms.URLInput(attrs={"placeholder": "https://"}),
            "description": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }
