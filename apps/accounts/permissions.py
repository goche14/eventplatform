from rest_framework.permissions import BasePermission


class IsSelfOrAdmin(BasePermission):
    """Allow users to modify only their own profile, unless they are staff."""

    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.is_staff
