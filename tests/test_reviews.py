import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestReviews:
    def test_confirmed_attendee_can_review(self, attendee_client, published_event, confirmed_registration):
        url = reverse("event-review-list", kwargs={"event_pk": published_event.pk})
        response = attendee_client.post(url, {"rating": 5, "comment": "Great!"}, format="json")
        assert response.status_code == status.HTTP_201_CREATED

    def test_unregistered_user_cannot_review(self, api_client, published_event):
        from apps.accounts.models import User
        u = User.objects.create_user(username="other", password="pass123", role="attendee")
        api_client.force_authenticate(user=u)
        url = reverse("event-review-list", kwargs={"event_pk": published_event.pk})
        response = api_client.post(url, {"rating": 3}, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_list_reviews_is_public(self, api_client, published_event):
        url = reverse("event-review-list", kwargs={"event_pk": published_event.pk})
        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
