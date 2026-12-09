from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Profile


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user_model = get_user_model()
        self.password = "Good-Horse-Battery-42!"
        self.user = self.user_model.objects.create_user(
            username="ada",
            email="ada@example.com",
            password=self.password,
        )

    def test_registration_creates_profile_and_signs_user_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "grace",
                "first_name": "Grace",
                "last_name": "Hopper",
                "email": "grace@example.com",
                "password1": "Green-Laptop-Sail-83!",
                "password2": "Green-Laptop-Sail-83!",
            },
        )

        self.assertRedirects(response, reverse("dashboard:index"))
        user = self.user_model.objects.get(username="grace")
        self.assertTrue(Profile.objects.filter(user=user).exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_user_can_log_in_with_email(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "ADA@EXAMPLE.COM", "password": self.password},
        )

        self.assertRedirects(response, reverse("dashboard:index"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_invalid_credentials_do_not_authenticate(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "ada", "password": "incorrect"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("dashboard:index"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('dashboard:index')}",
        )

    def test_logout_ends_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(response, reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse("accounts:profile"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('accounts:profile')}",
        )

    def test_user_can_update_profile_and_account_details(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("accounts:edit_profile"),
            {
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": "ada.updated@example.com",
                "biography": "Building useful learning systems.",
            },
        )

        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "ada.updated@example.com")
        self.assertEqual(self.user.get_full_name(), "Ada Lovelace")
        self.assertEqual(self.user.profile.biography, "Building useful learning systems.")

    def test_profile_rejects_duplicate_email(self):
        self.client.force_login(self.user)
        self.user_model.objects.create_user(
            username="other",
            email="taken@example.com",
            password=self.password,
        )

        response = self.client.post(
            reverse("accounts:edit_profile"),
            {
                "first_name": "",
                "last_name": "",
                "email": "taken@example.com",
                "biography": "",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("email", response.context["account_form"].errors)

    def test_user_can_change_password_and_remains_authenticated(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("accounts:change_password"),
            {
                "old_password": self.password,
                "new_password1": "New-Good-Password-99!",
                "new_password2": "New-Good-Password-99!",
            },
        )

        self.assertRedirects(response, reverse("accounts:profile"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("New-Good-Password-99!"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_settings_is_available_to_authenticated_user(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("accounts:settings"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Account settings")
