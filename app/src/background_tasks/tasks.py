import datetime as dt

import requests
from asgiref.sync import async_to_sync
from celery import shared_task
from celery.utils.log import get_task_logger
from channels.layers import get_channel_layer
from django.conf import settings
from django.db.models import Q
from src.notifications.models import Notification
from src.task.models import Task

logger = get_task_logger("background_tasks")

TELEGRAM_TOKEN = settings.ENV('TELEGRAM_TOKEN')

EXPIRE_DELAY1 = 60 * 60 * 24  # 1 day
EXPIRE_DELAY2 = 60 * 60 * 24 * 3  # 3 day


class ErrBotNotificationFailed(Exception):
    pass


def get_channels_group_user(user_id):
    return f"user_{user_id}"


@shared_task
def send_notification(task_id: str):
    task = Task.objects.prefetch_related("executors").select_related("project").get(id=task_id)
    channel_layer = get_channel_layer()

    for user in task.executors.all():
        n = Notification.objects.create(user=user, text="text")
        group = get_channels_group_user(user.id)
        deadline = task.get_deadline_as_str() + " (МСК)"

        data = {
            "id": str(task.id),
            "name": task.title,
            "description": task.description,
            "project": task.project.name,
            "is_owner": user == task.owner,
            "deadline_at": deadline,
        }

        async_to_sync(channel_layer.group_send)(
            group,
            {
                "type": "notification",
                "notification_id": str(n.id),
                "data": data,
                "group": group,
            }
        )


@shared_task
def send_bot_notification(tg_id, text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    payload = {
        "chat_id": tg_id,
        "text": text
    }
    response = requests.post(url, data=payload)
    if response.status_code != 200:
        logger.error("failed to notify user with tg_id=%s, details: %s", tg_id, response.json())


@shared_task
def notifications_check():
    import datetime as dt

    from celery.utils.log import get_task_logger
    logger = get_task_logger(__name__)

    notifications = Notification.objects.filter(ack=False).select_related("user").all()
    logger.debug("[notifications_check task] notifications: %s", notifications)

    for n in notifications:
        logger.debug("created_at", n.created_at, dt.datetime.now(dt.UTC))

        if not n.user.telegram_id:
            continue
        send_bot_notification(n.user.telegram_id, n.text)  # direct call?
        n.delete()


@shared_task
def task_expire_check():
    now = dt.datetime.now(dt.UTC)

    # Не особо гибкий вариант, требует пересмотра
    window = dt.timedelta(minutes=10.0)
    time1_min = now - window
    time1_max = now + window
    time2_min = now - window
    time2_max = now + window

    deadline_for_notify1_min = time1_min + dt.timedelta(seconds=EXPIRE_DELAY1)
    deadline_for_notify1_max = time1_max + dt.timedelta(seconds=EXPIRE_DELAY1)
    deadline_for_notify2_min = time2_min + dt.timedelta(seconds=EXPIRE_DELAY2)
    deadline_for_notify2_max = time2_max + dt.timedelta(seconds=EXPIRE_DELAY2)

    tasks = (
        Task.objects
        .filter(status=Task.Status.NOTOK)
        .filter(
            Q(deadline_at__range=(deadline_for_notify1_min, deadline_for_notify1_max)) |
            Q(deadline_at__range=(deadline_for_notify2_min, deadline_for_notify2_max)))
        .prefetch_related("executors").only("id", "title", "deadline_at")
    )

    logger.debug(f"task_expire_check: found {tasks.count()} tasks")

    for t in tasks:
        message = f"Истекает срок выполнения задания: '{t.title}'"
        users = t.executors.all()

        for user in users:
            send_notification.delay(user.id, message)
