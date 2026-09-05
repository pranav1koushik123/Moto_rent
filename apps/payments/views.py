from django.core.exceptions import ValidationError

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.bookings.models import Booking

from .models import Payment
from .serializers import PaymentSerializer
from .services import PaymentService
from drf_spectacular.utils import extend_schema_view, extend_schema
@extend_schema_view(
    list=extend_schema(
        summary="List my payments",
        description="Returns all payments belonging to the authenticated user's bookings."
    ),
    retrieve=extend_schema(
        summary="Get my payment",
        description="Returns details of a specific payment belonging to the authenticated user."
    ),
    create=extend_schema(
        summary="Create a payment",
        description="Creates a payment record for one of the authenticated user's bookings."
    ),
    update=extend_schema(
        summary="Update payment",
        description="Updates an existing payment."
    ),
    partial_update=extend_schema(
        summary="Partially update payment",
        description="Updates selected fields of an existing payment."
    ),
    destroy=extend_schema(
        summary="Delete payment",
        description="Deletes an existing payment."
    ),
)

class PaymentViewSet(viewsets.ModelViewSet):

    
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    def get_queryset(self):
        return Payment.objects.filter(
            booking__user=self.request.user
        )

    def create(self, request):

        booking_id = request.data.get("booking")

        if not booking_id:
            return Response(
                {
                    "booking": "Booking ID is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking = Booking.objects.get(
                booking_id=booking_id,
                user=request.user
            )

        except Booking.DoesNotExist:
            return Response(
                {
                    "booking": "Booking not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            payment = PaymentService.create_payment(
                booking
            )

        except ValidationError as e:
            return Response(
                e.message_dict,
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(payment)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    @action(
        detail=True,
        methods=["post"]
    )
    @extend_schema(
    summary="Verify payment",
    description="Verifies the payment associated with the selected payment record."
    )
    def verify(self, request, pk=None):

        payment = self.get_object()

        try:
            payment = PaymentService.verify_payment(
                payment
            )

        except ValidationError as e:
            return Response(
                e.message_dict,
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(payment)

        return Response(serializer.data)