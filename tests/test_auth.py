import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db
class TestRegister:
    def test_successful_registration(self, api_client):
        response = api_client.post(reverse("auth-register"), {
            "username": "newuser", "email": "new@test.com",
            "password": "StrongPass123!", "password_confirm": "StrongPass123!", "role": "attendee",
        })
        assert response.status_code == status.HTTP_201_CREATED

    def test_password_mismatch(self, api_client):
        response = api_client.post(reverse("auth-register"), {
            "username": "u2", "email": "u2@test.com",
            "password": "StrongPass123!", "password_confirm": "Wrong!", "role": "attendee",
        })
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    def test_missing_fields(self, api_client):
        response = api_client.post(reverse("auth-register"), {"username": "x"})
        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogin:
    def test_successful_login(self, api_client, attendee):
        response = api_client.post(reverse("auth-login"), {"username": "attendee1", "password": "testpass123"})
        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data and "refresh" in response.data

    def test_wrong_password(self, api_client, attendee):
        response = api_client.post(reverse("auth-login"), {"username": "attendee1", "password": "wrong"})
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
class TestMe:
    def test_get_profile(self, attendee_client):
        response = attendee_client.get(reverse("auth-me"))
        assert response.status_code == status.HTTP_200_OK
        assert response.data["username"] == "attendee1"

    def test_update_bio(self, attendee_client):
        response = attendee_client.patch(reverse("auth-me"), {"bio": "Hello world"})
        assert response.status_code == status.HTTP_200_OK

    def test_unauthenticated(self, api_client):
        response = api_client.get(reverse("auth-me"))
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
