import json

from channels.generic.websocket import AsyncWebsocketConsumer

from .models import Notification


def get_user_group_key(user_id):
    return f"user_{user_id}"


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user.is_anonymous:
            return

        self.user_group = get_user_group_key(user.id)
        await self.channel_layer.group_add(
                self.user_group,
                self.channel_name,
            )
        await self.accept()

    async def disconnect(self, close_code):
        if not hasattr(self, "user_group"):
            return

        await self.channel_layer.group_discard(
                self.user_group,
                self.channel_name
            )

    async def receive(self, text_data):
        event = json.loads(text_data)
        event_type = event.get("type")

        match event_type:
            case "notification_ack":
                await self.notification_ack(event)
            case _:
                return

    async def notification(self, event: dict):
        await self.send(json.dumps(event))

    async def notification_ack(self, event: dict):
        await Notification.objects.filter(id=event["notification_id"]).aupdate(ack=True)
