from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import Registration


class IsOrganizer(BasePermission):
    message = "Only organizers can perform this action."

    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.is_organizer
        )


class IsOwnerOrReadOnly(BasePermission):
    message = "You do not have permission to modify this event."

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return getattr(obj, "organizer", None) == request.user


class IsConfirmedAttendee(BasePermission):
    message = "You must have a confirmed registration to review this event."

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        if not (request.user and request.user.is_authenticated):
            return False
        event_pk = view.kwargs.get("event_pk")
        return Registration.objects.filter(
            user=request.user,
            event_id=event_pk,
            status=Registration.Status.CONFIRMED,
        ).exists()
