
from django.core.exceptions import ValidationError

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from apps.bookings.models import Booking

from .models import Payment
from .serializers import PaymentSerializer
from .services import PaymentService

from drf_spectacular.utils import extend_schema_view, extend_schema


@extend_schema_view(
    list=extend_schema(
        summary="List payments",
        description="Admins can view all payments. Customers can view only their own payments."
    ),
    retrieve=extend_schema(
        summary="Retrieve payment",
        description="Retrieve a payment belonging to the authenticated user or any payment for admins."
    ),
    create=extend_schema(
        summary="Create or retrieve payment",
        description="Creates a payment if none exists, otherwise returns the existing payment."
    ),
)
class PaymentViewSet(viewsets.ModelViewSet):

    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    # Payment records should not be edited or deleted directly.
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        """
        Only administrators can verify payments.
        Other actions require authentication.
        """
        if self.action == "verify":
            return [IsAdminUser()]

        return [IsAuthenticated()]

    def get_queryset(self):

        user = self.request.user

        # Admin can access all payments.
        if user.is_staff:
            queryset = Payment.objects.select_related(
                "booking",
                "booking__user",
                "booking__bike"
            ).all()

        # Customers can access only their payments.
        else:
            queryset = Payment.objects.filter(
                booking__user=user
            ).select_related(
                "booking",
                "booking__user",
                "booking__bike"
            )

        # Optional status filtering.
        payment_status = self.request.query_params.get("payment_status")

        if payment_status:
            queryset = queryset.filter(
                payment_status=payment_status.upper()
            )

        return queryset.order_by("-created_at")

    def create(self, request, *args, **kwargs):

        booking_id = request.data.get("booking")
        payment_method = request.data.get("payment_method")

        if not booking_id:
            return Response(
                {"booking": "Booking ID is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not payment_method:
            return Response(
                {"payment_method": "Payment method is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking = Booking.objects.get(
                booking_id=booking_id,
                user=request.user
            )

        except Booking.DoesNotExist:
            return Response(
                {"booking": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Check whether a payment already exists.
        existing_payment = Payment.objects.filter(
            booking=booking
        ).first()

        if existing_payment:

            # Update amount only if payment is still pending.
            if (
                existing_payment.payment_status == Payment.PaymentStatus.PENDING
                and existing_payment.amount != booking.total_amount
            ):
                existing_payment.amount = booking.total_amount
                existing_payment.save(update_fields=["amount"])

            serializer = self.get_serializer(existing_payment)

            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        try:
            payment = PaymentService.create_payment(
                booking=booking,
                payment_method=payment_method
            )

        except ValidationError as e:
            return Response(
                getattr(e, "message_dict", {"detail": e.messages}),
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(payment)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=True, methods=["post"])
    @extend_schema(
        summary="Verify payment",
        description="Only administrators can verify a pending payment."
    )
    def verify(self, request, pk=None):

        payment = self.get_object()

        try:
            payment = PaymentService.verify_payment(payment)

        except ValidationError as e:
            return Response(
                getattr(e, "message_dict", {"detail": e.messages}),
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = self.get_serializer(payment)

        return Response(serializer.data, status=status.HTTP_200_OK)
