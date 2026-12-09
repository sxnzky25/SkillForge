from django.contrib.auth import views as auth_views
from django.urls import path

from .forms import LoginForm
from .views import (
    SkillForgePasswordChangeView,
    edit_profile,
    profile,
    register,
    settings_page,
)

app_name = "accounts"

urlpatterns = [
    path("register/", register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="accounts/login.html",
            authentication_form=LoginForm,
        ),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(next_page="accounts:login"),
        name="logout",
    ),
    path("profile/", profile, name="profile"),
    path("profile/edit/", edit_profile, name="edit_profile"),
    path("password/change/", SkillForgePasswordChangeView.as_view(), name="change_password"),
    path("settings/", settings_page, name="settings"),
]
