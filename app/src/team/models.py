from django.db import models
from django.urls import reverse_lazy


class Team(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=30)
    admin = models.ForeignKey("users.User", on_delete=models.CASCADE, related_name="as_owner_teams")
    members = models.ManyToManyField("users.User", related_name="as_member_teams")

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse_lazy('team:list')
