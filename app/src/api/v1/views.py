from django.http.response import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, mixins, status
from src.api.permissions import HasValidClientPermission
from src.task.models import Task
from src.users.models import User

from .serializers import TaskSerializer


class UserTasksListView(generics.ListAPIView):
    permission_classes = [HasValidClientPermission]
    serializer_class = TaskSerializer

    def get_queryset(self):
        tg_id = self.kwargs.get("tg_id")
        user = get_object_or_404(User, telegram_id=tg_id)
        return Task.objects.select_related("project").filter(executors=user)


class SetTaskOkStatusView(mixins.RetrieveModelMixin, generics.GenericAPIView):
    permission_classes = [HasValidClientPermission]
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    lookup_url_kwarg = "task_id"

    def get(self, request, task_id):
        return self.retrieve(request)

    def post(self, request, task_id):  # change to patch
        task = get_object_or_404(Task, id=task_id)
        task.status = Task.Status.OK
        task.save(update_fields=["status"])
        return JsonResponse({"detail": f"Task {task.id} status set to OK"}, status=status.HTTP_200_OK)
