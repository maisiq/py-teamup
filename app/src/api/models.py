from secrets import token_urlsafe

from django.db import models


def generate_string():
    return token_urlsafe(32)


class APIClient(models.Model):
    name = models.CharField(max_length=100)
    client_id = models.CharField(primary_key=True, default=generate_string)
    client_secret = models.CharField(max_length=256)  # add hashing in the future
    scope = models.CharField(max_length=256, null=True, blank=True)
    scope = models.CharField(max_length=256, null=True, blank=True)
