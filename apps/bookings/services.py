
from math import ceil
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from rest_framework.exceptions import ValidationError

from .models import Booking
from apps.bikes.models import Bike


class BookingService:

    @staticmethod
    def create_booking(user, validated_data):
        """
        Create a booking after applying all business rules.
        """

        active_booking_exists = Booking.objects.filter(
            user=user,
            booking_status=Booking.BookingStatus.ACTIVE
        ).exists()

        if active_booking_exists:
            raise ValidationError(
                "You already have an active booking."
            )

        bike = validated_data["bike"]
        rented_at = validated_data["rented_at"]
        expected_return = validated_data["expected_return"]

        if bike.status != Bike.BikeStatus.AVAILABLE:
            raise ValidationError({
                "bike": "This bike is currently not available for booking."
            })

        BookingService.check_booking_overlap(
            bike,
            rented_at,
            expected_return
        )

        billable_hours = BookingService.calculate_billable_hours(
            rented_at,
            expected_return
        )

        total_amount = BookingService.calculate_total_amount(
            bike.rent_per_hour,
            billable_hours
        )

        with transaction.atomic():
            booking = Booking.objects.create(
                user=user,
                bike=bike,
                rented_at=rented_at,
                expected_return=expected_return,
                total_amount=total_amount
            )

            bike.status = Bike.BikeStatus.BOOKED
            bike.save(update_fields=["status"])

        return booking

    @staticmethod
    def check_booking_overlap(bike, rented_at, expected_return):
        """
        Check whether the bike is already booked
        during the requested time period.
        """

        overlapping_booking = Booking.objects.filter(
            bike=bike,
            booking_status=Booking.BookingStatus.ACTIVE,
            rented_at__lt=expected_return,
            expected_return__gt=rented_at
        ).exists()

        if overlapping_booking:
            raise ValidationError({
                "bike": (
                    "This bike is already booked for the selected time period."
                )
            })

    @staticmethod
    def calculate_billable_hours(rented_at, expected_return):
        """
        Calculate billable rental hours.
        """

        duration = expected_return - rented_at

        if duration < timedelta(minutes=30):
            raise ValidationError({
                "expected_return": (
                    "Minimum booking duration is 30 minutes."
                )
            })

        total_hours = duration.total_seconds() / 3600

        return ceil(total_hours)

    @staticmethod
    def calculate_total_amount(price_per_hour, billable_hours):
        """
        Calculate the rental charge.
        """

        return price_per_hour * billable_hours

    @staticmethod
    def complete_booking(booking):
        """
        Complete an active booking, calculate the fine,
        and update the final payable amount.
        """

        if booking.booking_status != Booking.BookingStatus.ACTIVE:
            raise ValidationError({
                "booking": (
                    "This booking has already been completed or cancelled."
                )
            })

        actual_return = timezone.now()

        late_duration = actual_return - booking.expected_return
        grace_period = timedelta(minutes=15)

        fine_amount = Decimal("0.00")

        if late_duration > grace_period:
            chargeable_late_duration = late_duration - grace_period

            late_hours = ceil(
                chargeable_late_duration.total_seconds() / 3600
            )

            fine_per_hour = (
                booking.bike.rent_per_hour * Decimal("0.30")
            )

            fine_amount = fine_per_hour * late_hours

        final_amount = booking.total_amount + fine_amount

        with transaction.atomic():
            booking.actual_return = actual_return
            booking.fine_amount = fine_amount
            booking.total_amount = final_amount
            booking.booking_status = Booking.BookingStatus.COMPLETED

            booking.save(
                update_fields=[
                    "actual_return",
                    "fine_amount",
                    "total_amount",
                    "booking_status"
                ]
            )

            booking.bike.status = Bike.BikeStatus.AVAILABLE
            booking.bike.save(update_fields=["status"])

        return booking

    @staticmethod
    def cancel_booking(booking):
        """
        Cancel an active booking and update the bike status.
        """

        with transaction.atomic():

            # Lock the booking row to prevent simultaneous updates.
            locked_booking = Booking.objects.select_for_update().get(
                pk=booking.pk
            )

            if (
                locked_booking.booking_status
                != Booking.BookingStatus.ACTIVE
            ):
                raise ValidationError({
                    "booking": (
                        "Only active bookings can be cancelled."
                    )
                })

            # Lock the associated bike row.
            bike = Bike.objects.select_for_update().get(
                pk=locked_booking.bike_id
            )

            locked_booking.booking_status = (
                Booking.BookingStatus.CANCELLED
            )

            locked_booking.save(
                update_fields=["booking_status"]
            )

            # Keep the bike BOOKED if another active booking exists.
            another_active_booking = Booking.objects.filter(
                bike=bike,
                booking_status=Booking.BookingStatus.ACTIVE
            ).exclude(
                pk=locked_booking.pk
            ).exists()

            if not another_active_booking:
                bike.status = Bike.BikeStatus.AVAILABLE
                bike.save(update_fields=["status"])

        return locked_booking
