from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from activities.models import LearningActivity
from projects.models import Project
from resources.models import LearningResource
from skills.models import Skill


class DashboardTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="dashboard-owner")
        self.other_user = user_model.objects.create_user(username="dashboard-other")
        self.client.force_login(self.user)
        self.today = timezone.localdate()

    def test_dashboard_summarizes_only_owned_records_and_excludes_future_activities(self):
        Project.objects.create(
            user=self.user,
            name="Completed work",
            status=Project.Status.COMPLETED,
        )
        Project.objects.create(
            user=self.user,
            name="Active work",
            status=Project.Status.IN_PROGRESS,
            progress=40,
        )
        Project.objects.create(
            user=self.other_user,
            name="Someone else's work",
            status=Project.Status.COMPLETED,
        )
        Skill.objects.create(
            user=self.user,
            name="Python",
            category=Skill.Category.PROGRAMMING,
            proficiency=Skill.Proficiency.INTERMEDIATE,
            progress=55,
        )
        Skill.objects.create(user=self.other_user, name="Java")
        LearningResource.objects.create(
            user=self.user,
            title="Django docs",
            url="https://docs.djangoproject.com/",
            status=LearningResource.Status.COMPLETED,
        )
        LearningResource.objects.create(
            user=self.other_user,
            title="Other resource",
            url="https://example.com/",
        )
        LearningActivity.objects.create(
            user=self.user,
            title="Read documentation",
            activity_date=self.today - timedelta(days=1),
            duration_minutes=35,
        )
        LearningActivity.objects.create(
            user=self.user,
            title="Practice Django",
            activity_date=self.today,
            duration_minutes=25,
        )
        LearningActivity.objects.create(
            user=self.user,
            title="Future session",
            activity_date=self.today + timedelta(days=1),
            duration_minutes=500,
        )
        LearningActivity.objects.create(
            user=self.other_user,
            title="Other user's session",
            activity_date=self.today,
            duration_minutes=800,
        )

        response = self.client.get(reverse("dashboard:index"))
        context = response.context

        self.assertEqual(context["project_total"], 2)
        self.assertEqual(context["project_completed"], 1)
        self.assertEqual(context["project_in_progress"], 1)
        self.assertEqual(context["project_average_progress"], 70)
        self.assertEqual(context["skill_total"], 1)
        self.assertEqual(context["resource_total"], 1)
        self.assertEqual(context["resource_completed"], 1)
        self.assertEqual(context["activity_total"], 2)
        self.assertEqual(context["learning_minutes"], 60)
        self.assertEqual(context["learning_hours"], 1.0)
        self.assertEqual(context["weekly_learning_minutes"], 60)
        self.assertEqual(context["monthly_learning_minutes"], 60)
        self.assertEqual(context["average_activity_minutes"], 30)
        self.assertEqual(
            context["chart_data"]["project_status"]["values"],
            [0, 1, 1, 0],
        )
        self.assertEqual(
            [activity.title for activity in context["recent_activities"]],
            ["Practice Django", "Read documentation"],
        )

    def test_empty_dashboard_has_zero_totals_and_empty_chart_series(self):
        response = self.client.get(reverse("dashboard:index"))
        context = response.context

        self.assertEqual(context["project_total"], 0)
        self.assertEqual(context["project_average_progress"], 0)
        self.assertEqual(context["learning_minutes"], 0)
        self.assertEqual(context["chart_data"]["skill_categories"]["values"], [])
        self.assertEqual(context["chart_data"]["learning_weeks"]["values"], [])
        self.assertContains(response, "Add a project to see your status breakdown here.")
