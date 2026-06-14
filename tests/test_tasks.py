import pytest
from unittest.mock import patch


@pytest.mark.django_db
class TestTasks:
    @patch("apps.notifications.tasks.EmailService.send")
    def test_confirmation_email_task(self, mock_send, attendee, published_event):
        from apps.events.models import Registration
        from apps.notifications.tasks import send_registration_confirmation_email
        reg = Registration.objects.create(
            user=attendee, event=published_event, status=Registration.Status.PENDING
        )
        send_registration_confirmation_email(reg.id)
        assert mock_send.called

    @patch("apps.notifications.tasks.EmailService.send")
    def test_daily_reminder_task(self, mock_send, attendee, published_event):
        from datetime import timedelta
        from django.utils import timezone
        from apps.events.models import Registration, Event
        tomorrow = timezone.now() + timedelta(days=1)
        event = Event.objects.create(
            title="Tomorrow Event", description="Tomorrow",
            organizer=published_event.organizer,
            status="published", event_type="online",
            start_date=tomorrow,
            end_date=tomorrow + timedelta(hours=2),
        )
        Registration.objects.create(
            user=attendee, event=event, status=Registration.Status.CONFIRMED
        )
        from apps.notifications.tasks import send_daily_reminders
        send_daily_reminders()
        assert mock_send.called
