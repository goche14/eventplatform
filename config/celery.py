import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("event_platform")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "send-daily-event-reminders": {
        "task": "apps.notifications.tasks.send_daily_reminders",
        "schedule": crontab(hour=9, minute=0),
    },
}
