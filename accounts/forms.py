from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = ("username", "first_name", "last_name", "email")

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        users = get_user_model()._default_manager
        if users.filter(username__iexact=username).exists():
            raise forms.ValidationError("An account with this username already exists.")
        if users.filter(email__iexact=username).exists():
            raise forms.ValidationError("This username is already used as an email address.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        users = get_user_model()._default_manager
        if users.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        if users.filter(username__iexact=email).exists():
            raise forms.ValidationError("This email address is already used as a username.")
        return email


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Username or email",
        widget=forms.TextInput(attrs={"autocomplete": "username"}),
    )
