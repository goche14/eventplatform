import logging
from celery import shared_task

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def send_registration_confirmation_email(self, registration_id: int) -> None:
    try:
        from apps.events.models import Registration
        from apps.notifications.services import EmailService

        registration = Registration.objects.select_related("user", "event").get(pk=registration_id)
        EmailService.send(
            subject=f"Registration Confirmation — {registration.event.title}",
            template_name="emails/registration_confirmation.html",
            context={
                "user": registration.user,
                "event": registration.event,
                "registration": registration,
            },
            recipient_list=[registration.user.email],
        )
        logger.info("Sent confirmation email to %s", registration.user.email)
    except Exception as exc:
        logger.error("send_registration_confirmation_email failed: %s", exc)
        raise self.retry(exc=exc, countdown=60)


@shared_task
def send_daily_reminders() -> None:
    from datetime import date, timedelta
    from django.utils import timezone
    from apps.events.models import Registration
    from apps.notifications.services import EmailService

    tomorrow_start = timezone.make_aware(
        timezone.datetime.combine(date.today() + timedelta(days=1), timezone.datetime.min.time())
    )
    tomorrow_end = timezone.make_aware(
        timezone.datetime.combine(date.today() + timedelta(days=2), timezone.datetime.min.time())
    )

    registrations = Registration.objects.filter(
        event__start_date__gte=tomorrow_start,
        event__start_date__lt=tomorrow_end,
        status=Registration.Status.CONFIRMED,
    ).select_related("user", "event")

    count = 0
    for reg in registrations:
        try:
            EmailService.send(
                subject=f"Reminder: {reg.event.title} is tomorrow!",
                template_name="emails/event_reminder.html",
                context={"user": reg.user, "event": reg.event, "registration": reg},
                recipient_list=[reg.user.email],
            )
            count += 1
        except Exception as exc:
            logger.error("Failed to send reminder to %s: %s", reg.user.email, exc)

    logger.info("Daily reminders sent: %d", count)
