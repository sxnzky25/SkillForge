from django import forms
from django.contrib.auth import get_user_model

from .models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("biography",)
        widgets = {
            "biography": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Tell yourself a little about your learning goals...",
                }
            )
        }


class AccountDetailsForm(forms.ModelForm):
    class Meta:
        model = get_user_model()
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        users = get_user_model()._default_manager.filter(email__iexact=email).exclude(
            pk=self.instance.pk
        )
        if users.exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email
