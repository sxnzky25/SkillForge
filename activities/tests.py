from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from projects.models import Project
from skills.models import Skill
from .models import LearningActivity


class LearningActivityModelTests(TestCase):
    def test_duration_must_be_positive(self):
        user = get_user_model().objects.create_user(username="activity-owner")
        activity = LearningActivity(
            user=user,
            title="Study Django",
            activity_date="2026-05-01",
            duration_minutes=0,
        )

        with self.assertRaises(ValidationError):
            activity.full_clean()


class LearningActivityViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="activity-view-owner")
        self.other_user = user_model.objects.create_user(username="activity-view-other")
        self.client.force_login(self.user)
        self.project = Project.objects.create(user=self.user, name="My project")
        self.other_project = Project.objects.create(
            user=self.other_user,
            name="Other user's project",
        )
        self.skill = Skill.objects.create(user=self.user, name="Python")
        self.other_skill = Skill.objects.create(
            user=self.other_user,
            name="Other user's skill",
        )
        self.activity = LearningActivity.objects.create(
            user=self.user,
            title="Python practice",
            activity_date=timezone.localdate(),
            duration_minutes=45,
            related_skill=self.skill,
            related_project=self.project,
        )
        self.other_activity = LearningActivity.objects.create(
            user=self.other_user,
            title="Private activity",
            activity_date=timezone.localdate(),
            duration_minutes=20,
        )

    def activity_form_data(self, **overrides):
        data = {
            "title": "Django practice",
            "description": "Worked through a Django lesson",
            "activity_date": timezone.localdate().isoformat(),
            "duration_minutes": "30",
            "related_skill": "",
            "related_project": "",
            "notes": "",
        }
        data.update(overrides)
        return data

    def test_activity_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("activities:list"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('activities:list')}",
        )

    def test_create_activity_assigns_owner_and_owned_relationships(self):
        response = self.client.post(
            reverse("activities:create"),
            self.activity_form_data(
                related_skill=str(self.skill.pk),
                related_project=str(self.project.pk),
            ),
        )

        self.assertRedirects(response, reverse("activities:list"))
        activity = LearningActivity.objects.get(title="Django practice")
        self.assertEqual(activity.user, self.user)
        self.assertEqual(activity.related_skill, self.skill)
        self.assertEqual(activity.related_project, self.project)

    def test_form_rejects_another_users_skill_or_project(self):
        skill_response = self.client.post(
            reverse("activities:create"),
            self.activity_form_data(related_skill=str(self.other_skill.pk)),
        )
        project_response = self.client.post(
            reverse("activities:create"),
            self.activity_form_data(related_project=str(self.other_project.pk)),
        )

        self.assertEqual(skill_response.status_code, 200)
        self.assertIn("related_skill", skill_response.context["form"].errors)
        self.assertEqual(project_response.status_code, 200)
        self.assertIn("related_project", project_response.context["form"].errors)
        self.assertFalse(LearningActivity.objects.filter(title="Django practice").exists())

    def test_duration_must_be_positive_in_the_form(self):
        response = self.client.post(
            reverse("activities:create"),
            self.activity_form_data(duration_minutes="0"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("duration_minutes", response.context["form"].errors)
        self.assertFalse(LearningActivity.objects.filter(title="Django practice").exists())

    def test_search_date_skill_and_project_filters_are_user_scoped(self):
        response = self.client.get(
            reverse("activities:list"),
            {
                "q": "Python",
                "date_from": timezone.localdate().isoformat(),
                "date_to": timezone.localdate().isoformat(),
                "skill": str(self.skill.pk),
                "project": str(self.project.pk),
                "sort": "duration",
            },
        )

        self.assertEqual(response.context["result_count"], 1)
        self.assertEqual(response.context["filtered_minutes"], 45)
        self.assertEqual(response.context["activities"][0], self.activity)

    def test_invalid_date_range_is_reported(self):
        response = self.client.get(
            reverse("activities:list"),
            {
                "date_from": (                timezone.localdate() + timedelta(days=1)).isoformat(),
                "date_to": timezone.localdate().isoformat(),
            },
        )

        self.assertEqual(response.context["result_count"], 0)
        self.assertContains(response, "The start date must be on or before the end date.")

    def test_activity_history_page_uses_owned_history(self):
        response = self.client.get(reverse("activities:history"))

        self.assertTrue(response.context["history_mode"])
        self.assertEqual(response.context["page_heading"], "Learning History")
        self.assertEqual(response.context["result_count"], 1)
        self.assertNotContains(response, "Private activity")

    def test_owner_can_view_update_and_delete_activity(self):
        detail_url = reverse("activities:detail", args=[self.activity.pk])
        update_url = reverse("activities:update", args=[self.activity.pk])
        delete_url = reverse("activities:delete", args=[self.activity.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 200)
        update_response = self.client.post(
            update_url,
            self.activity_form_data(title="Updated activity"),
        )
        self.assertRedirects(update_response, reverse("activities:list"))
        self.activity.refresh_from_db()
        self.assertEqual(self.activity.title, "Updated activity")

        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(LearningActivity.objects.filter(pk=self.activity.pk).exists())
        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse("activities:list"))
        self.assertFalse(LearningActivity.objects.filter(pk=self.activity.pk).exists())

    def test_user_cannot_view_edit_or_delete_another_users_activity(self):
        detail_url = reverse("activities:detail", args=[self.other_activity.pk])
        update_url = reverse("activities:update", args=[self.other_activity.pk])
        delete_url = reverse("activities:delete", args=[self.other_activity.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(self.client.get(update_url).status_code, 404)
        self.assertEqual(self.client.post(update_url, {}).status_code, 404)
        self.assertEqual(self.client.get(delete_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertTrue(
            LearningActivity.objects.filter(pk=self.other_activity.pk).exists()
        )
