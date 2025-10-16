from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from .forms import TeamCreationForm
from .models import Team


class TeamCreateView(LoginRequiredMixin, CreateView):
    model = Team
    form_class = TeamCreationForm
    template_name = "create_team.html"
    success_url = reverse_lazy("team:list")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.admin = self.request.user
        return super().form_valid(form)


class TeamListView(LoginRequiredMixin, ListView):
    template_name = "team_list.html"
    context_object_name = "teams"

    def get_queryset(self):
        user = self.request.user
        return Team.objects.filter(Q(admin=user) | Q(members=user)).distinct()


class TeamUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Team
    form_class = TeamCreationForm
    template_name = "create_team.html"

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.select_related("admin")

    def get_object(self, queryset=None):
        # optimization for less db calls
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        team = self.get_object()
        return self.request.user == team.admin

    def handle_no_permission(self):
        return redirect("/")


class TeamDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Team
    template_name = "team_detail.html"
    context_object_name = "team"

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.select_related("admin").prefetch_related("members", "projects")

    def get_object(self, queryset=None):
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        team = self.get_object()
        user = self.request.user
        return user == team.admin or user in team.members.all()

    def handle_no_permission(self):
        return redirect("/")
