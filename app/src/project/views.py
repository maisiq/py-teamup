from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import ProjectForm
from .models import Project


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = Project
    form_class = ProjectForm
    template_name = "project_create.html"
    success_url = reverse_lazy("project:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user  # Передаем пользователя в форму
        return kwargs


class ProjectListView(LoginRequiredMixin, ListView):
    context_object_name = "projects"
    template_name = "project_list.html"

    def get_queryset(self):
        user = self.request.user
        return Project.objects.filter(
            Q(members=user) | Q(team__admin=user)
        ).distinct().select_related("team")


class ProjectUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Project
    form_class = ProjectForm
    template_name = "project_create.html"
    success_url = "/"

    def get_object(self, queryset=None):
        # optimization for less db calls
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        project = self.get_object()
        user = self.request.user
        return user == project.team.admin

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.select_related("team__admin")

    def handle_no_permission(self):
        return redirect("/")


class ProjectDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Project
    template_name = "project_detail.html"
    context_object_name = "project"

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.select_related("team__admin").prefetch_related("members")

    def get_object(self, queryset=None):
        # optimization for less db calls
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        project = self.get_object()
        user = self.request.user
        return user == project.team.admin or user in project.members.all()

    def handle_no_permission(self):
        return redirect("/")
