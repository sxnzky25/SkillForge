from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.utils.http import urlencode
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import LearningResourceForm
from .models import LearningResource


class ResourceListView(LoginRequiredMixin, ListView):
    model = LearningResource
    template_name = "resources/list.html"
    context_object_name = "resources"
    paginate_by = 10
    sort_options = {
        "newest": ("-date_added",),
        "oldest": ("date_added",),
        "title": ("title",),
        "status": ("status", "title"),
    }

    def get_queryset(self):
        queryset = LearningResource.objects.filter(user=self.request.user)
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search)
                | Q(description__icontains=search)
                | Q(category__icontains=search)
            )

        resource_type = self.request.GET.get("type", "")
        status = self.request.GET.get("status", "")
        categories = self.get_user_categories()
        category = self.request.GET.get("category", "")
        if resource_type in LearningResource.ResourceType.values:
            queryset = queryset.filter(resource_type=resource_type)
        if status in LearningResource.Status.values:
            queryset = queryset.filter(status=status)
        if category in categories:
            queryset = queryset.filter(category=category)

        requested_sort = self.request.GET.get("sort", "newest")
        self.selected_sort = requested_sort if requested_sort in self.sort_options else "newest"
        return queryset.order_by(*self.sort_options[self.selected_sort])

    def get_user_categories(self):
        return list(
            LearningResource.objects.filter(user=self.request.user)
            .exclude(category="")
            .order_by("category")
            .values_list("category", flat=True)
            .distinct()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "active_nav": "resources",
                "search_query": self.request.GET.get("q", "").strip(),
                "selected_type": self.request.GET.get("type", ""),
                "selected_status": self.request.GET.get("status", ""),
                "selected_category": self.request.GET.get("category", ""),
                "selected_sort": self.selected_sort,
                "resource_types": LearningResource.ResourceType.choices,
                "statuses": LearningResource.Status.choices,
                "resource_categories": self.get_user_categories(),
                "sort_options": (
                    ("newest", "Recently added"),
                    ("oldest", "Oldest first"),
                    ("title", "Title"),
                    ("status", "Status"),
                ),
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


class ResourceDetailView(LoginRequiredMixin, DetailView):
    model = LearningResource
    template_name = "resources/detail.html"
    context_object_name = "resource"

    def get_queryset(self):
        return LearningResource.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "resources"
        return context


class ResourceCreateView(LoginRequiredMixin, CreateView):
    model = LearningResource
    form_class = LearningResourceForm
    template_name = "resources/form.html"
    success_url = reverse_lazy("resources:list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Learning resource saved.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "resources", "form_title": "Add learning resource"})
        return context


class ResourceUpdateView(LoginRequiredMixin, UpdateView):
    model = LearningResource
    form_class = LearningResourceForm
    template_name = "resources/form.html"
    success_url = reverse_lazy("resources:list")

    def get_queryset(self):
        return LearningResource.objects.filter(user=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Learning resource updated.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "resources", "form_title": "Edit learning resource"})
        return context


class ResourceDeleteView(LoginRequiredMixin, DeleteView):
    model = LearningResource
    template_name = "resources/delete_confirm.html"
    context_object_name = "resource"
    success_url = reverse_lazy("resources:list")

    def get_queryset(self):
        return LearningResource.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Learning resource deleted.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "resources"
        return context
