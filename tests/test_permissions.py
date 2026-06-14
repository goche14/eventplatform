import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestPermissions:
    def test_cannot_edit_another_organizers_event(self, another_organizer_client, published_event):
        url = reverse("event-detail", kwargs={"pk": published_event.pk})
        response = another_organizer_client.patch(url, {"title": "Hacked"}, format="json")
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_owner_can_edit_own_event(self, organizer_client, published_event):
        url = reverse("event-detail", kwargs={"pk": published_event.pk})
        response = organizer_client.patch(url, {"title": "Updated Title"}, format="json")
        assert response.status_code == status.HTTP_200_OK
        assert response.data["title"] == "Updated Title"

    def test_owner_can_delete_own_event(self, organizer_client, draft_event):
        url = reverse("event-detail", kwargs={"pk": draft_event.pk})
        response = organizer_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_non_owner_cannot_delete_event(self, another_organizer_client, published_event):
        url = reverse("event-detail", kwargs={"pk": published_event.pk})
        response = another_organizer_client.delete(url)
        assert response.status_code == status.HTTP_403_FORBIDDEN
