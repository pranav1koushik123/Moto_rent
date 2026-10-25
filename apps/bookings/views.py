from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from .permissions import BookingPermission
from .models import Booking
from .serializers import BookingSerializer
from .services import BookingService
from drf_spectacular.utils import extend_schema_view, extend_schema
@extend_schema_view(
    list=extend_schema(
        summary="List my bookings",
        description="Returns all bookings belonging to the authenticated user."
    ),
    retrieve=extend_schema(
        summary="Get my booking",
        description="Returns details of a specific booking belonging to the authenticated user."
    ),
    create=extend_schema(
        summary="Create a booking",
        description="Creates a new bike booking after applying the booking business rules."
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
    permission_classes = [IsAuthenticated,BookingPermission]

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        )


    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        booking = BookingService.create_booking(
            user=request.user,
            validated_data=serializer.validated_data
        )

        response_serializer = self.get_serializer(
            booking
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )


    @action(
        detail=True,
        methods=["post"]
    )
    @extend_schema(
    summary="Complete a booking",
    description="Completes an active booking and processes the final booking details."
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