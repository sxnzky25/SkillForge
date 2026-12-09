from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth.decorators import user_passes_test
from django.urls import reverse_lazy
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import RegistrationForm
from .forms_profile import AccountDetailsForm, ProfileForm
from .models import Profile


@user_passes_test(
    lambda user: not user.is_authenticated,
    login_url="dashboard:index",
)
@require_http_methods(["GET", "POST"])
def register(request):
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user, backend="accounts.backends.EmailOrUsernameBackend")
        messages.success(request, "Your SkillForge account is ready.")
        return redirect("dashboard:index")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    return render(
        request,
        "accounts/profile.html",
        {
            "profile": request.user.profile,
            "active_nav": "profile",
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    profile_instance, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        account_form = AccountDetailsForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, instance=profile_instance)
        if account_form.is_valid() and profile_form.is_valid():
            account_form.save()
            profile_form.save()
            messages.success(request, "Your profile was updated.")
            return redirect("accounts:profile")
    else:
        account_form = AccountDetailsForm(instance=request.user)
        profile_form = ProfileForm(instance=profile_instance)
    return render(
        request,
        "accounts/edit_profile.html",
        {
            "account_form": account_form,
            "profile_form": profile_form,
            "active_nav": "profile",
        },
    )


class SkillForgePasswordChangeView(PasswordChangeView):
    template_name = "accounts/change_password.html"
    success_url = reverse_lazy("accounts:profile")

    def form_valid(self, form):
        messages.success(self.request, "Your password was changed.")
        return super().form_valid(form)


@login_required
def settings_page(request):
    return render(
        request,
        "accounts/settings.html",
        {
            "active_nav": "settings",
        },
    )
