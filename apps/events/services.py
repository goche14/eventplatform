from django.core.exceptions import ValidationError
from django.db import IntegrityError
from .models import Event, Registration, Review, EventMedia


class EventService:

    @staticmethod
    def create_event(organizer, validated_data: dict) -> Event:
        tags = validated_data.pop("tags", [])
        event = Event.objects.create(organizer=organizer, **validated_data)
        if tags:
            event.tags.set(tags)
        return event

    @staticmethod
    def update_event(event: Event, validated_data: dict) -> Event:
        tags = validated_data.pop("tags", None)
        for attr, value in validated_data.items():
            setattr(event, attr, value)
        event.save()
        if tags is not None:
            event.tags.set(tags)
        return event


class RegistrationService:

    @staticmethod
    def register_user(user, event: Event) -> Registration:
        if Registration.objects.filter(user=user, event=event).exists():
            raise ValidationError("You are already registered for this event.")
        if event.is_full:
            raise ValidationError(
                f"This event has reached its maximum capacity of {event.max_attendees} attendees."
            )
        try:
            return Registration.objects.create(
                user=user, event=event, status=Registration.Status.PENDING
            )
        except IntegrityError:
            raise ValidationError("You are already registered for this event.")

    @staticmethod
    def update_status(registration: Registration, new_status: str) -> Registration:
        registration.status = new_status
        registration.save(update_fields=["status"])
        return registration

    @staticmethod
    def cancel_registration(registration: Registration) -> Registration:
        registration.status = Registration.Status.CANCELLED
        registration.save(update_fields=["status"])
        return registration


class ReviewService:

    @staticmethod
    def create_review(user, event: Event, validated_data: dict) -> Review:
        if Review.objects.filter(user=user, event=event).exists():
            raise ValidationError("You have already reviewed this event.")
        return Review.objects.create(user=user, event=event, **validated_data)

    @staticmethod
    def update_review(review: Review, validated_data: dict) -> Review:
        for attr, value in validated_data.items():
            setattr(review, attr, value)
        review.save()
        return review


class EventMediaService:

    @staticmethod
    def upload_media(event: Event, file) -> EventMedia:
        return EventMedia.objects.create(event=event, file=file)
