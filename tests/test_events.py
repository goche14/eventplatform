import pytest
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from rest_framework import status


@pytest.mark.django_db
class TestEventCreate:
    def test_organizer_creates_event(self, organizer_client, category):
        response = organizer_client.post(reverse("event-list"), {
            "title": "New Event", "description": "Desc",
            "status": "draft", "event_type": "online",
            "start_date": (timezone.now() + timedelta(days=5)).isoformat(),
            "end_date": (timezone.now() + timedelta(days=5, hours=2)).isoformat(),
            "max_attendees": 100,
        }, format="json")
        assert response.status_code == status.HTTP_201_CREATED

    def test_attendee_forbidden(self, attendee_client):
        response = attendee_client.post(reverse("event-list"), {
            "title": "x", "description": "x", "status": "draft", "event_type": "online",
            "start_date": (timezone.now() + timedelta(days=5)).isoformat(),
            "end_date": (timezone.now() + timedelta(days=5, hours=2)).isoformat(),
        }, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_unauthenticated_forbidden(self, api_client):
        response = api_client.post(reverse("event-list"), {}, format="json")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestEventList:
    def test_list_events(self, api_client, published_event):
        response = api_client.get(reverse("event-list"))
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] >= 1

    def test_filter_by_status(self, api_client, published_event, draft_event):
        response = api_client.get(reverse("event-list") + "?status=published")
        assert response.status_code == status.HTTP_200_OK
        for e in response.data["results"]:
            assert e["status"] == "published"

    def test_search(self, api_client, published_event):
        response = api_client.get(reverse("event-list") + f"?search={published_event.title[:5]}")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] >= 1


@pytest.mark.django_db
class TestEventStats:
    def test_stats_endpoint(self, api_client, published_event):
        response = api_client.get(reverse("event-stats"))
        assert response.status_code == status.HTTP_200_OK
        assert "total_events" in response.data
        assert "top_events" in response.data
