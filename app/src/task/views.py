from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DetailView, ListView, UpdateView, View
from django.views.generic.detail import SingleObjectMixin
from src.background_tasks import tasks

from .forms import TaskCreationForm
from .models import Task


class UserTaskListView(LoginRequiredMixin, ListView):
    template_name = 'task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        return (
            Task.objects
            .filter(executors=self.request.user)
            .select_related("project", "owner")
            .prefetch_related("executors")
        )


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskCreationForm
    template_name = "create_task.html"

    def get_success_url(self):
        return "/"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user  # Передаем пользователя в форму
        return kwargs

    def get_initial(self):
        initial = super().get_initial()
        initial["deadline_at"] = timezone.now() + timezone.timedelta(days=7)
        return initial

    def form_valid(self, form):
        # делаем текущего пользователя владельцем задачи
        form.instance.owner = self.request.user
        response = super().form_valid(form)

        users = form.cleaned_data.get("executors")

        # отправляем уведомления о новой задаче
        for u in users:
            tasks.send_notification.delay(str(self.object.id))
        return response

    def get_context_data(self, **kwargs):
        """Добавляем дополнительный контекст в шаблон"""
        context = super().get_context_data(**kwargs)
        context["current_time"] = timezone.now()
        return context


class TaskUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Task
    form_class = TaskCreationForm
    template_name = "create_task.html"

    def get_object(self, queryset=None):
        # optimization for less db calls
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        task = self.get_object()
        user = self.request.user
        return user == task.owner or user in task.executors.all()

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.select_related("project", "owner").prefetch_related("executors")

    def handle_no_permission(self):
        return redirect("/")


class TaskSetStatusView(LoginRequiredMixin, UserPassesTestMixin, SingleObjectMixin, View):
    success_url = reverse_lazy()
    queryset = Task.objects.prefetch_related("executors").select_related("owner")

    def post(self, request, *args, **kwargs):
        task = self.get_object()
        task.status = Task.Status.OK
        task.save(update_fields=["status"])
        return redirect(reverse_lazy("task:detail", kwargs={"pk": task.id}))

    def get_object(self, queryset=None):
        # optimization for less db calls
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        task = self.get_object()
        user = self.request.user
        return user == task.owner or user in task.executors.all()

    def handle_no_permission(self):
        return redirect("/")


class TaskDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Task
    template_name = "task_detail.html"
    context_object_name = "task"

    def get_queryset(self):
        qs = super().get_queryset()
        return qs.select_related("project__team__admin")

    def get_object(self, queryset=None):
        # optimization for less db calls
        if hasattr(self, "object"):
            return self.object
        self.object = super().get_object(queryset)
        return self.object

    def test_func(self):
        task = self.get_object()
        user = self.request.user
        return user == task.project.team.admin or user in task.executors.all()

    def handle_no_permission(self):
        return redirect("/")
