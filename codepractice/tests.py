from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import PracticeProblem


class CodePracticeTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="practice-user",
            password="Practice-Password-42!",
        )
        self.client.force_login(self.user)
        self.problem = PracticeProblem.objects.get(
            language=PracticeProblem.Language.PYTHON
        )

    def test_practice_page_requires_authentication(self):
        self.client.logout()

        response = self.client.get(reverse("codepractice:index"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('codepractice:index')}",
        )

    def test_page_lists_languages_without_rendering_saved_answer(self):
        response = self.client.get(reverse("codepractice:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python")
        self.assertContains(response, "JavaScript")
        self.assertContains(response, "C++")
        self.assertContains(response, "Check Answer")
        self.assertContains(response, "This page does not run code.")
        self.assertNotContains(response, self.problem.expected_answer)

    def test_exact_saved_answer_is_correct(self):
        response = self.client.post(
            reverse("codepractice:index"),
            {
                "problem": self.problem.pk,
                "code": self.problem.expected_answer,
            },
        )

        self.assertContains(response, "Correct!")

    def test_line_endings_and_outer_whitespace_are_normalized(self):
        submitted = f"\r\n  {self.problem.expected_answer}\r\n"
        response = self.client.post(
            reverse("codepractice:index"),
            {"problem": self.problem.pk, "code": submitted},
        )

        self.assertContains(response, "Correct!")

    def test_nonmatching_answer_returns_try_again(self):
        response = self.client.post(
            reverse("codepractice:index"),
            {"problem": self.problem.pk, "code": "print('a different answer')"},
        )

        self.assertContains(response, "Try Again")
        self.assertNotContains(response, self.problem.expected_answer)

    def test_user_can_select_a_different_language_problem(self):
        problem = PracticeProblem.objects.get(
            language=PracticeProblem.Language.CPP
        )

        response = self.client.get(
            reverse("codepractice:index"),
            {"problem": problem.pk},
        )

        self.assertEqual(response.context["problem"], problem)
        self.assertContains(response, "C++ practice")
        self.assertNotContains(response, problem.expected_answer)
