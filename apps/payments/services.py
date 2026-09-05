from django.core.exceptions import ValidationError
from django.utils import timezone
from apps.bookings.models import Booking

from .models import Payment


class PaymentService:

    @staticmethod
    def create_payment(booking):

        # Booking must be completed
        if booking.booking_status != Booking.BookingStatus.COMPLETED:
            raise ValidationError(
                {
                    "booking": "Payment can only be created for completed bookings."
                }
            )

        # Prevent duplicate payments
        if Payment.objects.filter(
            booking=booking
        ).exists():
            raise ValidationError(
                {
                    "payment": "Payment already exists for this booking."
                }
            )

        payment = Payment.objects.create(
            booking=booking,
            amount=booking.total_amount + booking.fine_amount,
            payment_method=Payment.PaymentMethod.UPI,
            payment_status=Payment.PaymentStatus.PENDING,
        )

        return payment
    
    def verify_payment(payment):

        if payment.payment_status == Payment.PaymentStatus.SUCCESS:
            raise ValidationError(
                {
                    "payment":"Payment has already been verified."
                }
            )
        if payment.payment_status == Payment.PaymentStatus.FAILED:
            raise ValidationError(
                {
                    "payment":"Failded payments cannot be Verified."
                }
            )
        payment.payment_status = Payment.PaymentStatus.SUCCESS
        payment.paid_at=timezone.now()
        payment.save()
        return payment