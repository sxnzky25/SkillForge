from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.utils.http import urlencode
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import SkillForm
from .models import Skill


class SkillListView(LoginRequiredMixin, ListView):
    model = Skill
    template_name = "skills/list.html"
    context_object_name = "skills"
    paginate_by = 10
    sort_options = {
        "updated": ("-updated_at",),
        "name": ("name",),
        "progress": ("-progress", "name"),
        "proficiency": ("proficiency", "name"),
    }

    def get_queryset(self):
        queryset = Skill.objects.filter(user=self.request.user).select_related(
            "related_project"
        )
        search = self.request.GET.get("q", "").strip()
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(description__icontains=search)
                | Q(notes__icontains=search)
            )

        category = self.request.GET.get("category", "")
        proficiency = self.request.GET.get("proficiency", "")
        if category in Skill.Category.values:
            queryset = queryset.filter(category=category)
        if proficiency in Skill.Proficiency.values:
            queryset = queryset.filter(proficiency=proficiency)

        requested_sort = self.request.GET.get("sort", "updated")
        self.selected_sort = requested_sort if requested_sort in self.sort_options else "updated"
        return queryset.order_by(*self.sort_options[self.selected_sort])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "active_nav": "skills",
                "search_query": self.request.GET.get("q", "").strip(),
                "selected_category": self.request.GET.get("category", ""),
                "selected_proficiency": self.request.GET.get("proficiency", ""),
                "selected_sort": self.selected_sort,
                "categories": Skill.Category.choices,
                "proficiency_levels": Skill.Proficiency.choices,
                "sort_options": (
                    ("updated", "Recently updated"),
                    ("name", "Name"),
                    ("progress", "Progress"),
                    ("proficiency", "Proficiency"),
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


class SkillDetailView(LoginRequiredMixin, DetailView):
    model = Skill
    template_name = "skills/detail.html"
    context_object_name = "skill"

    def get_queryset(self):
        return Skill.objects.filter(user=self.request.user).select_related(
            "related_project"
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "skills"
        return context


class SkillCreateView(LoginRequiredMixin, CreateView):
    model = Skill
    form_class = SkillForm
    template_name = "skills/form.html"
    success_url = reverse_lazy("skills:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        if kwargs.get("instance") is None:
            kwargs["instance"] = Skill(user=self.request.user)
        return kwargs

    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, "Skill added.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "skills", "form_title": "Add skill"})
        return context


class SkillUpdateView(LoginRequiredMixin, UpdateView):
    model = Skill
    form_class = SkillForm
    template_name = "skills/form.html"
    success_url = reverse_lazy("skills:list")

    def get_queryset(self):
        return Skill.objects.filter(user=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Skill updated.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({"active_nav": "skills", "form_title": "Edit skill"})
        return context


class SkillDeleteView(LoginRequiredMixin, DeleteView):
    model = Skill
    template_name = "skills/delete_confirm.html"
    context_object_name = "skill"
    success_url = reverse_lazy("skills:list")

    def get_queryset(self):
        return Skill.objects.filter(user=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Skill deleted.")
        return super().delete(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["active_nav"] = "skills"
        return context
