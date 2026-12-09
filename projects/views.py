from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.utils.http import urlencode
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ProjectForm
from .models import Project


class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = "projects/list.html"
    context_object_name = "projects"
    paginate_by = 8
    sort_options = {
        "updated": ("-updated_at",),
        "name": ("name",),
        "due_date": ("due_date", "name"),
        "priority": ("priority", "name"),
        "progress": ("-progress", "name"),
    }

    def get_queryset(self):
        queryset = Project.objects.filter(user=self.request.user)
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(tech_stack__icontains=search)
            )

        category = self.request.GET.get("category", "")
        status = self.request.GET.get("status", "")
        priority = self.request.GET.get("priority", "")
        if category in Project.Category.values:
            queryset = queryset.filter(category=category)
        if status in Project.Status.values:
            queryset = queryset.filter(status=status)
        if priority in Project.Priority.values:
            queryset = queryset.filter(priority=priority)

        requested_sort = self.request.GET.get("sort", "updated")
        self.selected_sort = requested_sort if requested_sort in self.sort_options else "updated"
        return queryset.order_by(*self.sort_options[self.selected_sort])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "active_nav": "projects",
                "search_query": self.request.GET.get("q", "").strip(),
                "selected_category": self.request.GET.get("category", ""),
                "selected_status": self.request.GET.get("status", ""),
                "selected_priority": self.request.GET.get("priority", ""),
                "selected_sort": self.selected_sort,
                "categories": Project.Category.choices,
                "statuses": Project.Status.choices,
                "priorities": Project.Priority.choices,
                "sort_options": (
                    ("updated", "Recently updated"),
                    ("name", "Name"),
                    ("due_date", "Due date"),
                    ("priority", "Priority"),
                    ("progress", "Progress"),
                ),
            }
        )
        query = self.request.GET.copy()
        for key, page in (
            ("previous_query", context["page_obj"].previous_page_number if context["page_obj"].has_previous() else None),
            ("next_query", context["page_obj"].next_page_number if context["page_obj"].has_next() else None),
        ):
            if page is not None:
                page_query = query.copy()
                page_query["page"] = page
                context[key] = urlencode(page_query)
        return context


class ProjectDetailView(LoginRequiredMixin, DetailView):
    model = Project
    template_name = "projects/detail.html"
    context_object_name = "project"

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "projects"
        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = "projects/form.html"
    success_url = reverse_lazy("projects:list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Project created.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "projects", "form_title": "Add project"})
        return context


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = "projects/form.html"
    success_url = reverse_lazy("projects:list")

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Project updated.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "projects", "form_title": "Edit project"})
        return context


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = "projects/delete_confirm.html"
    context_object_name = "project"
    success_url = reverse_lazy("projects:list")

    def get_queryset(self):
        return Project.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Project deleted.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "projects"
        return context
