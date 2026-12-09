from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .services import get_dashboard_data


@login_required
def index(request):
    context = get_dashboard_data(request.user)
    context["active_nav"] = "dashboard"
    return render(
        request,
        "dashboard/index.html",
        context,
    )
