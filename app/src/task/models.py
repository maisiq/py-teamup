import pytz
from django.db import models
from uuid_v7.base import uuid7


class Task(models.Model):

    class Status(models.TextChoices):  # for now only 2 choices for simplicity
        OK = "ok", "OK"
        NOTOK = "notok", "NOT OK"

    id = models.CharField(editable=False, primary_key=True, default=uuid7)
    title = models.CharField(max_length=128, null=False, blank=False)
    description = models.TextField()
    project = models.ForeignKey("project.Project", on_delete=models.CASCADE, related_name="tasks")
    deadline_at = models.DateTimeField(null=False, blank=False)
    owner = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="as_owner_tasks")
    executors = models.ManyToManyField("users.User", blank=True, null=True, related_name="as_executor_tasks")
    status = models.CharField(choices=Status.choices, default=Status.NOTOK)

    def __str__(self):
        return self.title

    def get_deadline_as_str(self, tz="Europe/Moscow"):
        dt_tz = self.deadline_at.astimezone(pytz.timezone(tz))
        return dt_tz.strftime('%d.%m.%Y %H:%M')
