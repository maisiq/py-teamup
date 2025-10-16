from django.urls import path

from . import consumers

urlpatterns = [
    path("ws/notifications/", consumers.ChatConsumer.as_asgi()),
]
