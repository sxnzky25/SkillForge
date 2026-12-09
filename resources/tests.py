from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import LearningResource


class LearningResourceModelTests(TestCase):
    def test_completed_resource_gets_completion_date(self):
        user = get_user_model().objects.create_user(username="resource-owner")
        resource = LearningResource.objects.create(
            user=user,
            title="Django docs",
            url="https://docs.djangoproject.com/",
            status=LearningResource.Status.COMPLETED,
        )

        self.assertEqual(resource.date_completed, timezone.localdate())

    def test_reopened_resource_clears_completion_date(self):
        user = get_user_model().objects.create_user(username="resource-owner")
        resource = LearningResource.objects.create(
            user=user,
            title="Django docs",
            url="https://docs.djangoproject.com/",
            status=LearningResource.Status.COMPLETED,
        )
        resource.status = LearningResource.Status.LEARNING
        resource.save()

        self.assertIsNone(resource.date_completed)


class ResourceViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="resource-view-owner")
        self.other_user = user_model.objects.create_user(username="resource-view-other")
        self.client.force_login(self.user)
        self.resource = LearningResource.objects.create(
            user=self.user,
            title="Django documentation",
            url="https://docs.djangoproject.com/",
            resource_type=LearningResource.ResourceType.DOCUMENTATION,
            category="Python",
            status=LearningResource.Status.LEARNING,
        )
        self.other_resource = LearningResource.objects.create(
            user=self.other_user,
            title="Private Django reference",
            url="https://example.com/private",
            resource_type=LearningResource.ResourceType.DOCUMENTATION,
            category="Python",
            status=LearningResource.Status.LEARNING,
        )

    def resource_form_data(self, **overrides):
        data = {
            "title": "Python learning article",
            "url": "https://example.com/python",
            "resource_type": LearningResource.ResourceType.ARTICLE,
            "category": "Python",
            "status": LearningResource.Status.SAVED,
            "description": "A useful article",
            "notes": "",
        }
        data.update(overrides)
        return data

    def test_resource_list_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("resources:list"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('resources:list')}",
        )

    def test_create_resource_assigns_owner(self):
        response = self.client.post(
            reverse("resources:create"),
            self.resource_form_data(),
        )

        self.assertRedirects(response, reverse("resources:list"))
        resource = LearningResource.objects.get(title="Python learning article")
        self.assertEqual(resource.user, self.user)

    def test_resource_form_rejects_invalid_url(self):
        response = self.client.post(
            reverse("resources:create"),
            self.resource_form_data(url="not a valid URL"),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            LearningResource.objects.filter(title="Python learning article").exists()
        )
        self.assertIn("url", response.context["form"].errors)

    def test_search_and_filters_return_only_matching_owned_resources(self):
        response = self.client.get(
            reverse("resources:list"),
            {
                "q": "Django",
                "type": LearningResource.ResourceType.DOCUMENTATION,
                "category": "Python",
                "status": LearningResource.Status.LEARNING,
                "sort": "title",
            },
        )

        self.assertEqual(response.context["page_obj"].paginator.count, 1)
        self.assertEqual(response.context["resources"][0], self.resource)
        self.assertNotContains(response, "Private Django reference")

    def test_resource_list_paginates_and_preserves_filters(self):
        for number in range(11):
            LearningResource.objects.create(
                user=self.user,
                title=f"Page resource {number:02}",
                url=f"https://example.com/page-{number}",
                resource_type=LearningResource.ResourceType.ARTICLE,
                category="Pagination",
                status=LearningResource.Status.SAVED,
            )
        params = {
            "q": "Page resource",
            "type": LearningResource.ResourceType.ARTICLE,
            "category": "Pagination",
            "status": LearningResource.Status.SAVED,
            "sort": "title",
        }

        first_page = self.client.get(reverse("resources:list"), params)

        self.assertEqual(first_page.context["page_obj"].paginator.count, 11)
        self.assertEqual(len(first_page.context["resources"]), 10)
        self.assertIn("next_query", first_page.context)
        second_page = self.client.get(
            reverse("resources:list"),
            {**params, "page": 2},
        )
        self.assertEqual(len(second_page.context["resources"]), 1)

    def test_owner_can_view_update_and_delete_resource(self):
        detail_url = reverse("resources:detail", args=[self.resource.pk])
        update_url = reverse("resources:update", args=[self.resource.pk])
        delete_url = reverse("resources:delete", args=[self.resource.pk])

        detail_response = self.client.get(detail_url)
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, 'target="_blank"')

        update_response = self.client.post(
            update_url,
            self.resource_form_data(title="Updated resource"),
        )
        self.assertRedirects(update_response, reverse("resources:list"))
        self.resource.refresh_from_db()
        self.assertEqual(self.resource.title, "Updated resource")

        self.assertEqual(self.client.get(delete_url).status_code, 200)
        self.assertTrue(
            LearningResource.objects.filter(pk=self.resource.pk).exists()
        )
        delete_response = self.client.post(delete_url)
        self.assertRedirects(delete_response, reverse("resources:list"))
        self.assertFalse(
            LearningResource.objects.filter(pk=self.resource.pk).exists()
        )

    def test_user_cannot_view_edit_or_delete_another_users_resource(self):
        detail_url = reverse("resources:detail", args=[self.other_resource.pk])
        update_url = reverse("resources:update", args=[self.other_resource.pk])
        delete_url = reverse("resources:delete", args=[self.other_resource.pk])

        self.assertEqual(self.client.get(detail_url).status_code, 404)
        self.assertEqual(self.client.get(update_url).status_code, 404)
        self.assertEqual(self.client.post(update_url, {}).status_code, 404)
        self.assertEqual(self.client.get(delete_url).status_code, 404)
        self.assertEqual(self.client.post(delete_url).status_code, 404)
        self.assertTrue(
            LearningResource.objects.filter(pk=self.other_resource.pk).exists()
        )
