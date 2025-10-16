from django.urls import path

from .views import SetTaskOkStatusView, UserTasksListView

urlpatterns = [
    path("tasks/user/<int:tg_id>/", UserTasksListView.as_view()),
    path("tasks/<uuid:task_id>/", SetTaskOkStatusView.as_view()),
]
