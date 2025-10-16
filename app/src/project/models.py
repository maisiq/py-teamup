from django.db import models


class Project(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=128)
    team = models.ForeignKey("team.Team", on_delete=models.CASCADE, related_name="projects")
    members = models.ManyToManyField("users.User", related_name="projects")

    def __str__(self):
        return self.name
