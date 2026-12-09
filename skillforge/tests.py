from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse


class ApplicationSmokeTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="route-smoke-user",
            password="Route-Smoke-Password-42!",
        )

    def test_public_auth_routes_render(self):
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("accounts:register")).status_code, 200)

    def test_protected_feature_routes_redirect_when_logged_out(self):
        routes = (
            "dashboard:index",
            "projects:list",
            "skills:list",
            "resources:list",
            "activities:list",
            "accounts:profile",
            "accounts:settings",
        )

        for route_name in routes:
            with self.subTest(route_name=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 302)
                self.assertIn(reverse("accounts:login"), response.url)

    def test_authenticated_feature_routes_render(self):
        self.client.force_login(self.user)
        routes = (
            "dashboard:index",
            "projects:list",
            "skills:list",
            "resources:list",
            "activities:list",
            "accounts:profile",
            "accounts:settings",
        )

        for route_name in routes:
            with self.subTest(route_name=route_name):
                self.assertEqual(self.client.get(reverse(route_name)).status_code, 200)

    @override_settings(DEBUG=False)
    def test_custom_not_found_handler_renders_skillforge_page(self):
        response = self.client.get("/definitely-not-a-real-skillforge-page/")

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "We could not find that page.", status_code=404)
        self.assertContains(response, "SkillForge", status_code=404)
