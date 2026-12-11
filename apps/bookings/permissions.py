
from rest_framework.permissions import BasePermission, SAFE_METHODS


class BookingPermission(BasePermission):
    """
    Customers can view their own bookings and create bookings.
    Admins can view all bookings and manage bookings through
    explicitly supported custom actions.
    """

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        # Allow GET, HEAD and OPTIONS.
        if request.method in SAFE_METHODS:
            return True

        # Allow customers and admins to create bookings.
        if view.action == "create":
            return True

        # Allow the explicitly supported booking actions.
        if view.action in ["complete", "cancel"]:
            return True

        # Deny other write operations.
        return False

    def has_object_permission(self, request, view, obj):

        user = request.user

        # Administrators can access all booking objects.
        if user.is_staff:
            return True

        # Customers can access only their own bookings.
        return obj.user_id == user.id
