from django.urls import path

from .views import (
    TaskCreateView,
    TaskDetailView,
    TaskSetStatusView,
    TaskUpdateView,
    UserTaskListView,
)

app_name = "task"

urlpatterns = [
    path("", UserTaskListView.as_view(), name="user"),
    path("create/", TaskCreateView.as_view(), name="create"),
    path("<uuid:pk>/status/", TaskSetStatusView.as_view(), name="status"),
    path("<uuid:pk>/", TaskDetailView.as_view(), name="detail"),
    path("<uuid:pk>/edit", TaskUpdateView.as_view(), name="update"),
]
