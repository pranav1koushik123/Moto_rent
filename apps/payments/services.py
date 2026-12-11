
from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.bookings.models import Booking
from .models import Payment


class PaymentService:

    @staticmethod
    def create_payment(booking, payment_method):

        # Only completed bookings can be paid.
        if booking.booking_status != Booking.BookingStatus.COMPLETED:
            raise ValidationError({
                "booking": "Payment is allowed only for completed bookings."
            })

        # Validate payment method.
        valid_methods = [
            choice[0]
            for choice in Payment.PaymentMethod.choices
        ]

        if payment_method not in valid_methods:
            raise ValidationError({
                "payment_method": "Invalid payment method."
            })

        # Prevent duplicate payments.
        if Payment.objects.filter(booking=booking).exists():
            raise ValidationError({
                "payment": "Payment already exists for this booking."
            })

        # booking.total_amount already includes any fine.
        payment = Payment.objects.create(
            booking=booking,
            amount=booking.total_amount,
            payment_method=payment_method,
            payment_status=Payment.PaymentStatus.PENDING
        )

        return payment

    @staticmethod
    def verify_payment(payment):

        # Prevent verifying an already successful payment.
        if payment.payment_status == Payment.PaymentStatus.SUCCESS:
            raise ValidationError({
                "payment": "This payment has already been verified."
            })

        # Failed payments cannot be verified directly.
        if payment.payment_status == Payment.PaymentStatus.FAILED:
            raise ValidationError({
                "payment": "Failed payments cannot be verified."
            })

        # Only pending payments can be verified.
        if payment.payment_status != Payment.PaymentStatus.PENDING:
            raise ValidationError({
                "payment": "Only pending payments can be verified."
            })

        payment.payment_status = Payment.PaymentStatus.SUCCESS
        payment.paid_at = timezone.now()

        payment.save(update_fields=[
            "payment_status",
            "paid_at",
            "updated_at"
        ])

        return payment
