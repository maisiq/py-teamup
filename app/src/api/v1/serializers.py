from rest_framework import serializers
from src.task.models import Task


class TaskSerializer(serializers.ModelSerializer):
    project_name = serializers.CharField(source="project.name", read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "project_name",
            "deadline_at",
            "status",
        ]
