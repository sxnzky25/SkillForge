from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from projects.models import Project
from .models import Skill


class SkillModelTests(TestCase):
    def test_skill_cannot_reference_another_users_project(self):
        user_model = get_user_model()
        owner = user_model.objects.create_user(username="skill-owner")
        other_user = user_model.objects.create_user(username="other-owner")
        other_project = Project.objects.create(
            user=other_user,
            name="Other user's project",
        )
        skill = Skill(
            user=owner,
            name="Python",
            related_project=other_project,
        )

        with self.assertRaises(ValidationError) as error:
            skill.full_clean()

        self.assertIn("related_project", error.exception.message_dict)


class SkillViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="skill-view-owner")
        self.other_user = user_model.objects.create_user(username="skill-view-other")
        self.client.force_login(self.user)
        self.project = Project.objects.create(user=self.user, name="My project")
        self.other_project = Project.objects.create(
            user=self.other_user,
            name="Other user's project",
        )
        self.skill = Skill.objects.create(
            user=self.user,
            name="Python",
            category=Skill.Category.PROGRAMMING,
            proficiency=Skill.Proficiency.INTERMEDIATE,
            progress=65,
            related_project=self.project,
        )
        self.other_skill = Skill.objects.create(
            user=self.other_user,
            name="Private skill",
        )

    def skill_form_data(self, **overrides):
        data = {
            "name": "Django",
            "category": Skill.Category.BACKEND,
            "proficiency": Skill.Proficiency.BEGINNER,
            "progress": "15",
            "date_started": "",
            "last_practiced": "",
            "related_project": "",
            "description": "Learning the Django framework",
            "notes": "",
        }
        data.update(overrides)
        return data

    def test_skill_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("skills:list"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('skills:list')}",
        )

    def test_create_skill_assigns_owner_and_accepts_owned_project(self):
        response = self.client.post(
            reverse("skills:create"),
            self.skill_form_data(related_project=str(self.project.pk)),
        )

        self.assertRedirects(response, reverse("skills:list"))
        skill = Skill.objects.get(name="Django")
        self.assertEqual(skill.user, self.user)
        self.assertEqual(skill.related_project, self.project)

    def test_form_rejects_another_users_project_id(self):
        response = self.client.post(
            reverse("skills:create"),
            self.skill_form_data(related_project=str(self.other_project.pk)),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Skill.objects.filter(name="Django").exists())
        self.assertIn("related_project", response.context["form"].errors)

    def test_skill_form_rejects_progress_above_one_hundred(self):
        response = self.client.post(
            reverse("skills:create"),
            self.skill_form_data(progress="101"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Django", list(Skill.objects.values_list("name", flat=True)))
        self.assertIn("progress", response.context["form"].errors)

    def test_search_filters_sorting_and_pagination_are_user_scoped(self):
        for number in range(10):
            Skill.objects.create(
                user=self.user,
                name=f"Python topic {number:02}",
                category=Skill.Category.PROGRAMMING,
                proficiency=Skill.Proficiency.INTERMEDIATE,
                progress=number,
            )
        Skill.objects.create(
            user=self.other_user,
            name="Python private",
            category=Skill.Category.PROGRAMMING,
            proficiency=Skill.Proficiency.INTERMEDIATE,
        )
        params = {
            "q": "Python",
            "category": Skill.Category.PROGRAMMING,
            "proficiency": Skill.Proficiency.INTERMEDIATE,
            "sort": "name",
        }

        first_page = self.client.get(reverse("skills:list"), params)

        self.assertEqual(first_page.context["page_obj"].paginator.count, 11)
        self.assertEqual(len(first_page.context["skills"]), 10)
        self.assertEqual(first_page.context["skills"][0].name, "Python")
        self.assertNotContains(first_page, "Python private")
        self.assertIn("next_query", first_page.context)

        second_page = self.client.get(
            reverse("skills:list"),
            {**params, "page": 2},
        )
        self.assertEqual(len(second_page.context["skills"]), 1)
        self.assertEqual(second_page.context["search_query"], "Python")

    def test_owner_can_view_update_and_delete_skill(self):
        detail_url = reverse("skills:detail", args=[self.skill.pk])
        update_url = reverse("skills:update", args=[self.skill.pk])
        delete_url = reverse("skills:delete", args=[self.skill.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 200)
        update_response = self.client.post(
            update_url,
            self.skill_form_data(name="Updated skill"),
        )
        self.assertRedirects(update_response, reverse("skills:list"))
        self.skill.refresh_from_db()
        self.assertEqual(self.skill.name, "Updated skill")

        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(Skill.objects.filter(pk=self.skill.pk).exists())
        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse("skills:list"))
        self.assertFalse(Skill.objects.filter(pk=self.skill.pk).exists())

    def test_user_cannot_view_edit_or_delete_another_users_skill(self):
        detail_url = reverse("skills:detail", args=[self.other_skill.pk])
        update_url = reverse("skills:update", args=[self.other_skill.pk])
        delete_url = reverse("skills:delete", args=[self.other_skill.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(self.client.get(update_url).status_code, 404)
        self.assertEqual(self.client.post(update_url, {}).status_code, 404)
        self.assertEqual(self.client.get(delete_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertTrue(Skill.objects.filter(pk=self.other_skill.pk).exists())
