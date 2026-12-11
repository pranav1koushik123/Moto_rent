
from django.db.models import Q

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action

from drf_spectacular.utils import extend_schema_view, extend_schema

from .permissions import BookingPermission
from .models import Booking
from .serializers import BookingSerializer
from .services import BookingService


@extend_schema_view(
    list=extend_schema(
        summary="List bookings",
        description="Admins can view all bookings. Customers can view their own bookings."
    ),
    retrieve=extend_schema(
        summary="Get booking details",
        description="Returns booking details accessible to the authenticated user."
    ),
    create=extend_schema(
        summary="Create a booking",
        description="Creates a new bike booking after applying booking business rules."
    ),
    update=extend_schema(
        summary="Update booking",
        description="Updates an existing booking."
    ),
    partial_update=extend_schema(
        summary="Partially update booking",
        description="Updates selected fields of an existing booking."
    ),
    destroy=extend_schema(
        summary="Delete booking",
        description="Deletes an existing booking."
    ),
)
class BookingViewSet(ModelViewSet):

    serializer_class = BookingSerializer

    permission_classes = [
        IsAuthenticated,
        BookingPermission
    ]

    def get_queryset(self):

        queryset = Booking.objects.select_related(
            "user",
            "bike"
        )

        if not self.request.user.is_staff:
            queryset = queryset.filter(
                user=self.request.user
            )

        booking_status = self.request.query_params.get("status")

        if booking_status in Booking.BookingStatus.values:
            queryset = queryset.filter(
                booking_status=booking_status
            )

        search = self.request.query_params.get("search")

        if search:

            search_query = (
                Q(user__username__icontains=search) |
                Q(user__email__icontains=search) |
                Q(bike__name__icontains=search) |
                Q(bike__bike_number__icontains=search)
            )

            if search.isdigit():
                search_query |= Q(booking_id=int(search))

            queryset = queryset.filter(search_query)

        return queryset.order_by("-created_at")

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        booking = BookingService.create_booking(
            user=request.user,
            validated_data=serializer.validated_data
        )

        response_serializer = self.get_serializer(booking)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="complete"
    )
    @extend_schema(
        summary="Complete a booking",
        description="Completes an active booking and calculates the final amount."
    )
    def complete(self, request, pk=None):

        booking = self.get_object()

        completed_booking = BookingService.complete_booking(
            booking
        )

        serializer = self.get_serializer(
            completed_booking
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="cancel",
        permission_classes=[IsAuthenticated]
    )
    @extend_schema(
        summary="Cancel a booking",
        description="Allows an admin to cancel an active booking and release its bike."
    )
    def cancel(self, request, pk=None):

        # Only admin/staff users can cancel bookings.
        if not request.user.is_staff:
            return Response(
                {
                    "detail": "Only administrators can cancel bookings."
                },
                status=status.HTTP_403_FORBIDDEN
            )

        booking = self.get_object()

        cancelled_booking = BookingService.cancel_booking(
            booking
        )

        serializer = self.get_serializer(
            cancelled_booking
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
