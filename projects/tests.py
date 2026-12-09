from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Project


class ProjectModelTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="project-owner",
            password="test-password",
        )

    def test_completed_project_is_saved_as_fully_complete(self):
        project = Project.objects.create(
            user=self.user,
            name="Finished project",
            status=Project.Status.COMPLETED,
        )

        self.assertEqual(project.progress, 100)
        self.assertEqual(project.completion_date, timezone.localdate())

    def test_due_date_cannot_precede_start_date(self):
        project = Project(
            user=self.user,
            name="Invalid dates",
            start_date=date(2026, 5, 2),
            due_date=date(2026, 5, 1),
        )

        with self.assertRaises(ValidationError):
            project.full_clean()

    def test_reopened_project_clears_its_completion_date(self):
        project = Project.objects.create(
            user=self.user,
            name="Reopened project",
            status=Project.Status.COMPLETED,
        )
        project.status = Project.Status.IN_PROGRESS
        project.progress = 70
        project.save()

        self.assertIsNone(project.completion_date)


class ProjectViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="project-view-owner")
        self.other_user = user_model.objects.create_user(username="project-view-other")
        self.client.force_login(self.user)
        self.project = Project.objects.create(
            user=self.user,
            name="Owned project",
            category=Project.Category.PYTHON,
            status=Project.Status.IN_PROGRESS,
            priority=Project.Priority.HIGH,
            progress=35,
        )
        self.other_project = Project.objects.create(
            user=self.other_user,
            name="Private project",
        )

    def project_form_data(self, **overrides):
        data = {
            "name": "New SkillForge project",
            "description": "A project description",
            "category": Project.Category.PYTHON,
            "tech_stack": "Python, Django",
            "status": Project.Status.IN_PROGRESS,
            "priority": Project.Priority.MEDIUM,
            "progress": "20",
            "start_date": "",
            "due_date": "",
            "github_url": "",
            "demo_url": "",
            "notes": "",
        }
        data.update(overrides)
        return data

    def test_project_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("projects:list"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('projects:list')}",
        )

    def test_create_project_assigns_authenticated_owner(self):
        response = self.client.post(
            reverse("projects:create"),
            self.project_form_data(),
        )

        self.assertRedirects(response, reverse("projects:list"))
        project = Project.objects.get(name="New SkillForge project")
        self.assertEqual(project.user, self.user)

    def test_project_form_rejects_progress_above_one_hundred(self):
        response = self.client.post(
            reverse("projects:create"),
            self.project_form_data(progress="101"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Project.objects.filter(name="New SkillForge project").exists())
        self.assertIn("progress", response.context["form"].errors)

    def test_search_filters_sorting_and_pagination_are_user_scoped(self):
        for number in range(10):
            Project.objects.create(
                user=self.user,
                name=f"Python Project {number:02}",
                category=Project.Category.PYTHON,
                status=Project.Status.IN_PROGRESS,
                priority=Project.Priority.HIGH,
            )
        Project.objects.create(
            user=self.other_user,
            name="Python Project private",
            category=Project.Category.PYTHON,
            status=Project.Status.IN_PROGRESS,
            priority=Project.Priority.HIGH,
        )
        params = {
            "q": "Python",
            "category": Project.Category.PYTHON,
            "status": Project.Status.IN_PROGRESS,
            "priority": Project.Priority.HIGH,
            "sort": "name",
        }

        first_page = self.client.get(reverse("projects:list"), params)

        self.assertEqual(first_page.context["page_obj"].paginator.count, 10)
        self.assertEqual(len(first_page.context["projects"]), 8)
        self.assertEqual(first_page.context["projects"][0].name, "Python Project 00")
        self.assertNotContains(first_page, "Python Project private")
        self.assertIn("next_query", first_page.context)

        second_page = self.client.get(
            reverse("projects:list"),
            {**params, "page": 2},
        )
        self.assertEqual(len(second_page.context["projects"]), 2)
        self.assertEqual(second_page.context["search_query"], "Python")

    def test_owner_can_view_update_and_delete_project(self):
        detail_url = reverse("projects:detail", args=[self.project.pk])
        update_url = reverse("projects:update", args=[self.project.pk])
        delete_url = reverse("projects:delete", args=[self.project.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 200)
        update_response = self.client.post(
            update_url,
            self.project_form_data(name="Updated project"),
        )
        self.assertRedirects(update_response, reverse("projects:list"))
        self.project.refresh_from_db()
        self.assertEqual(self.project.name, "Updated project")

        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(Project.objects.filter(pk=self.project.pk).exists())
        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse("projects:list"))
        self.assertFalse(Project.objects.filter(pk=self.project.pk).exists())

    def test_user_cannot_view_edit_or_delete_another_users_project(self):
        detail_url = reverse("projects:detail", args=[self.other_project.pk])
        update_url = reverse("projects:update", args=[self.other_project.pk])
        delete_url = reverse("projects:delete", args=[self.other_project.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(self.client.get(update_url).status_code, 404)
        self.assertEqual(self.client.post(update_url, {}).status_code, 404)
        self.assertEqual(self.client.get(delete_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertTrue(Project.objects.filter(pk=self.other_project.pk).exists())
