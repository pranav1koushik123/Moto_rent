
from rest_framework.permissions import BasePermission, SAFE_METHODS


class BookingPermission(BasePermission):
    def has_permission(self, request, view):
        # Allow read-only requests.
        if request.method in SAFE_METHODS:
            return True

        # Allow creating a booking.
        if view.action == "create":
            return True

        # Allow completing a booking through the custom action.
        if view.action == "complete":
            return True

        # Deny other write operations.
        return False
