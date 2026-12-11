
from django.db.models import ProtectedError

from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import extend_schema_view, extend_schema

from .models import Bike
from .serializers import BikeSerializer
from .permissions import IsAdminOrReadOnly

from apps.bookings.models import Booking
from apps.reviews.models import Review
from apps.reviews.serializers import BikeReviewSerializer


@extend_schema_view(
    list=extend_schema(
        summary="List all bikes",
        description="Returns a list of bikes available in the system."
    ),
    retrieve=extend_schema(
        summary="Get bike details",
        description="Returns detailed information about a specific bike."
    ),
    create=extend_schema(
        summary="Create a bike",
        description="Creates a new bike in the rental system."
    ),
    update=extend_schema(
        summary="Update a bike",
        description="Updates all fields of an existing bike."
    ),
    partial_update=extend_schema(
        summary="Partially update a bike",
        description="Updates selected fields of an existing bike."
    ),
    destroy=extend_schema(
        summary="Delete a bike",
        description="Deletes a bike only when it has no booking history."
    ),
)
class BikeViewSet(viewsets.ModelViewSet):

    queryset = Bike.objects.all()
    serializer_class = BikeSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]

    def perform_update(self, serializer):

        bike = self.get_object()

        new_status = serializer.validated_data.get(
            "status",
            bike.status
        )

        active_booking_exists = Booking.objects.filter(
            bike=bike,
            booking_status=Booking.BookingStatus.ACTIVE
        ).exists()

        if new_status == Bike.BikeStatus.AVAILABLE and active_booking_exists:
            raise ValidationError({
                "status": (
                    "This bike has an active booking. "
                    "It cannot be marked as available."
                )
            })

        if new_status == Bike.BikeStatus.BOOKED and not active_booking_exists:
            raise ValidationError({
                "status": (
                    "A bike cannot be marked as booked "
                    "without an active booking."
                )
            })

        if (
            new_status in [
                Bike.BikeStatus.MAINTENANCE,
                Bike.BikeStatus.SOLD
            ]
            and active_booking_exists
        ):
            raise ValidationError({
                "status": (
                    "This bike has an active booking. "
                    "Complete or cancel the booking before changing its status."
                )
            })

        serializer.save()

    def perform_destroy(self, instance):

        booking_exists = Booking.objects.filter(
            bike=instance
        ).exists()

        if booking_exists:
            raise ValidationError({
                "detail": (
                    "This bike cannot be deleted because booking history exists. "
                    "Preserving booking records is important."
                )
            })

        try:
            instance.delete()

        except ProtectedError:
            raise ValidationError({
                "detail": "This bike cannot be deleted because related records exist."
            })

    @action(
        detail=True,
        methods=["get"],
        url_path="reviews"
    )
    def reviews(self, request, pk=None):

        """
        Get all reviews for a specific bike.
        """

        bike = self.get_object()

        reviews = Review.objects.filter(
            booking__bike=bike
        ).select_related(
            "booking",
            "booking__user",
            "booking__bike"
        )

        serializer = BikeReviewSerializer(
            reviews,
            many=True
        )

        return Response(serializer.data)
