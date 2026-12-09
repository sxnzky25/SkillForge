from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods

from .forms import AnswerSubmissionForm
from .models import PracticeProblem


def normalize_answer(answer):
    return answer.replace("\r\n", "\n").replace("\r", "\n").strip()


@login_required
@require_http_methods(["GET", "POST"])
def index(request):
    problems = PracticeProblem.objects.all()
    selected_problem_id = request.POST.get("problem") or request.GET.get("problem")
    if selected_problem_id:
        problem = get_object_or_404(problems, pk=selected_problem_id)
    else:
        problem = problems.first()

    if problem is None:
        return render(
            request,
            "codepractice/index.html",
            {
                "active_nav": "practice",
                "problems": problems,
                "form": AnswerSubmissionForm(initial={"code": ""}),
                "empty_problem_list": True,
            },
        )

    form = AnswerSubmissionForm(
        request.POST if request.method == "POST" else None,
        initial={"code": problem.starter_code},
    )
    result = None
    if request.method == "POST" and form.is_valid():
        result = (
            "correct"
            if normalize_answer(form.cleaned_data["code"])
            == normalize_answer(problem.expected_answer)
            else "try_again"
        )

    return render(
        request,
        "codepractice/index.html",
        {
            "active_nav": "practice",
            "problems": problems,
            "problem": problem,
            "form": form,
            "result": result,
        },
    )
