import pytest
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from apps.accounts.models import User
from apps.events.models import Category, Tag, Event, Registration


@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def organizer(db):
    return User.objects.create_user(
        username="organizer1", email="organizer@test.com",
        password="testpass123", role=User.Role.ORGANIZER,
    )

@pytest.fixture
def attendee(db):
    return User.objects.create_user(
        username="attendee1", email="attendee@test.com",
        password="testpass123", role=User.Role.ATTENDEE,
    )

@pytest.fixture
def another_organizer(db):
    return User.objects.create_user(
        username="organizer2", email="organizer2@test.com",
        password="testpass123", role=User.Role.ORGANIZER,
    )

@pytest.fixture
def organizer_client(api_client, organizer):
    api_client.force_authenticate(user=organizer)
    return api_client

@pytest.fixture
def attendee_client(api_client, attendee):
    api_client.force_authenticate(user=attendee)
    return api_client

@pytest.fixture
def another_organizer_client(api_client, another_organizer):
    api_client.force_authenticate(user=another_organizer)
    return api_client

@pytest.fixture
def category(db):
    return Category.objects.create(name="Technology")

@pytest.fixture
def published_event(db, organizer, category):
    return Event.objects.create(
        title="Published Test Event", description="A test event",
        organizer=organizer, category=category,
        status=Event.Status.PUBLISHED, event_type=Event.EventType.ONLINE,
        start_date=timezone.now() + timedelta(days=7),
        end_date=timezone.now() + timedelta(days=7, hours=3),
        max_attendees=50,
    )

@pytest.fixture
def draft_event(db, organizer, category):
    return Event.objects.create(
        title="Draft Event", description="A draft event",
        organizer=organizer, category=category,
        status=Event.Status.DRAFT, event_type=Event.EventType.OFFLINE,
        start_date=timezone.now() + timedelta(days=14),
        end_date=timezone.now() + timedelta(days=14, hours=2),
    )

@pytest.fixture
def full_event(db, organizer, category):
    return Event.objects.create(
        title="Full Event", description="A full event",
        organizer=organizer, category=category,
        status=Event.Status.PUBLISHED, event_type=Event.EventType.OFFLINE,
        start_date=timezone.now() + timedelta(days=3),
        end_date=timezone.now() + timedelta(days=3, hours=2),
        max_attendees=1,
    )

@pytest.fixture
def confirmed_registration(db, attendee, published_event):
    return Registration.objects.create(
        user=attendee, event=published_event,
        status=Registration.Status.CONFIRMED,
    )
