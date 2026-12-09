from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q, Sum
from django.urls import reverse_lazy
from django.utils.dateparse import parse_date
from django.utils.http import urlencode
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from projects.models import Project
from skills.models import Skill

from .forms import LearningActivityForm
from .models import LearningActivity


class ActivityListView(LoginRequiredMixin, ListView):
    model = LearningActivity
    template_name = "activities/list.html"
    context_object_name = "activities"
    paginate_by = 10
    sort_options = {
        "newest": ("-activity_date", "-created_at"),
        "oldest": ("activity_date", "created_at"),
        "duration": ("-duration_minutes", "-activity_date"),
        "title": ("title",),
    }

    def get_queryset(self):
        queryset = LearningActivity.objects.filter(user=self.request.user).select_related(
            "related_skill",
            "related_project",
        )
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(notes__icontains=search)
            )

        self.filter_error = ""
        date_from_text = self.request.GET.get("date_from", "")
        date_to_text = self.request.GET.get("date_to", "")
        date_from = parse_date(date_from_text) if date_from_text else None
        date_to = parse_date(date_to_text) if date_to_text else None
        if (date_from_text and date_from is None) or (date_to_text and date_to is None):
            self.filter_error = "Enter valid dates to filter learning history."
            queryset = queryset.none()
        elif date_from and date_to and date_from > date_to:
            self.filter_error = "The start date must be on or before the end date."
            queryset = queryset.none()
        else:
            if date_from:
                queryset = queryset.filter(activity_date__gte=date_from)
            if date_to:
                queryset = queryset.filter(activity_date__lte=date_to)

        skill_id = self.request.GET.get("skill", "")
        if skill_id.isdecimal() and Skill.objects.filter(
            user=self.request.user,
            pk=skill_id,
        ).exists():
            queryset = queryset.filter(related_skill_id=skill_id)

        project_id = self.request.GET.get("project", "")
        if project_id.isdecimal() and Project.objects.filter(
            user=self.request.user,
            pk=project_id,
        ).exists():
            queryset = queryset.filter(related_project_id=project_id)

        requested_sort = self.request.GET.get("sort", "newest")
        self.selected_sort = requested_sort if requested_sort in self.sort_options else "newest"
        return queryset.order_by(*self.sort_options[self.selected_sort])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        queryset = self.get_queryset()
        total_minutes = queryset.aggregate(total_minutes=Sum("duration_minutes"))
        context.update(
            {
                "active_nav": "activities",
                "history_mode": False,
                "search_query": self.request.GET.get("q", "").strip(),
                "date_from": self.request.GET.get("date_from", ""),
                "date_to": self.request.GET.get("date_to", ""),
                "selected_skill": self.request.GET.get("skill", ""),
                "selected_project": self.request.GET.get("project", ""),
                "selected_sort": self.selected_sort,
                "filter_error": self.filter_error,
                "skills": Skill.objects.filter(user=self.request.user).order_by("name"),
                "projects": Project.objects.filter(user=self.request.user).order_by("name"),
                "sort_options": (
                    ("newest", "Newest first"),
                    ("oldest", "Oldest first"),
                    ("duration", "Longest sessions"),
                    ("title", "Title"),
                ),
                "result_count": queryset.count(),
                "filtered_minutes": total_minutes["total_minutes"] or 0,
                "filtered_hours": round((total_minutes["total_minutes"] or 0) / 60, 1),
            }
        )
        query = self.request.GET.copy()
        if context["page_obj"].has_previous():
            page_query = query.copy()
            page_query["page"] = context["page_obj"].previous_page_number()
            context["previous_query"] = urlencode(page_query)
        if context["page_obj"].has_next():
            page_query = query.copy()
            page_query["page"] = context["page_obj"].next_page_number()
            context["next_query"] = urlencode(page_query)
        return context


class ActivityHistoryView(ActivityListView):
    history_mode = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"history_mode": True, "page_heading": "Learning History"})
        return context


class ActivityDetailView(LoginRequiredMixin, DetailView):
    model = LearningActivity
    template_name = "activities/detail.html"
    context_object_name = "activity"

    def get_queryset(self):
        return LearningActivity.objects.filter(user=self.request.user).select_related(
            "related_skill",
            "related_project",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "activities"
        return context


class ActivityCreateView(LoginRequiredMixin, CreateView):
    model = LearningActivity
    form_class = LearningActivityForm
    template_name = "activities/form.html"
    success_url = reverse_lazy("activities:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        if kwargs.get("instance") is None:
            kwargs["instance"] = LearningActivity(user=self.request.user)
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Learning activity recorded.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "activities", "form_title": "Record learning activity"})
        return context


class ActivityUpdateView(LoginRequiredMixin, UpdateView):
    model = LearningActivity
    form_class = LearningActivityForm
    template_name = "activities/form.html"
    success_url = reverse_lazy("activities:list")

    def get_queryset(self):
        return LearningActivity.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Learning activity updated.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "activities", "form_title": "Edit learning activity"})
        return context


class ActivityDeleteView(LoginRequiredMixin, DeleteView):
    model = LearningActivity
    template_name = "activities/delete_confirm.html"
    context_object_name = "activity"
    success_url = reverse_lazy("activities:list")

    def get_queryset(self):
        return LearningActivity.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Learning activity deleted.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "activities"
        return context
