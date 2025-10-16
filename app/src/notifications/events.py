from pydantic import BaseModel


class NotificationEvent(BaseModel):
    type: str
    notification_id: str
