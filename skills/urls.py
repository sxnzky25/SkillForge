from django.urls import path

from .views import (
    SkillCreateView,
    SkillDeleteView,
    SkillDetailView,
    SkillListView,
    SkillUpdateView,
)

app_name = "skills"

urlpatterns = [
    path("", SkillListView.as_view(), name="list"),
    path("add/", SkillCreateView.as_view(), name="create"),
    path("<int:pk>/", SkillDetailView.as_view(), name="detail"),
    path("<int:pk>/edit/", SkillUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", SkillDeleteView.as_view(), name="delete"),
]
