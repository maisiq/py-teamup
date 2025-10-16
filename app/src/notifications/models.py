from django.db import models
from uuid_v7.base import uuid7


class Notification(models.Model):
    id = models.CharField(default=uuid7, primary_key=True)
    ack = models.BooleanField(default=False)
    user = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="notifications")
    created_at = models.DateTimeField(auto_now_add=True)
    text = models.TextField()

    def __str__(self):
        return self.text
