import pytest
from django.urls import reverse
from rest_framework import status
from apps.events.models import Registration


@pytest.mark.django_db
class TestRegistrations:
    def test_attendee_can_register(self, attendee_client, published_event):
        url = reverse("event-registration-list", kwargs={"event_pk": published_event.pk})
        response = attendee_client.post(url)
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["status"] == "pending"

    def test_duplicate_registration_fails(self, attendee_client, published_event):
        url = reverse("event-registration-list", kwargs={"event_pk": published_event.pk})
        attendee_client.post(url)
        response = attendee_client.post(url)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_full_event_registration_fails(self, attendee_client, full_event, organizer):
        Registration.objects.create(
            user=organizer, event=full_event, status=Registration.Status.CONFIRMED
        )
        url = reverse("event-registration-list", kwargs={"event_pk": full_event.pk})
        response = attendee_client.post(url)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_unauthenticated_cannot_register(self, api_client, published_event):
        url = reverse("event-registration-list", kwargs={"event_pk": published_event.pk})
        response = api_client.post(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
