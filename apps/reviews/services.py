from django.db import transaction
from rest_framework.exceptions import ValidationError

from .models import Review
from apps.bookings.models import Booking


class ReviewService:

    @staticmethod
    def create_review(user, validated_data):
        """
        Create a review after applying all business rules.
        """

        booking = validated_data["booking"]
        rating = validated_data["rating"]
        review_text = validated_data.get("review_text")

        # Rule 1:
        # Only the booking owner can review
        if booking.user != user:
            raise ValidationError(
                {
                    "booking": "You can only review your own booking."
                }
            )

        # Rule 2:
        # Booking must be completed
        if booking.booking_status != Booking.BookingStatus.COMPLETED:
            raise ValidationError(
                {
                    "booking": "Only completed bookings can be reviewed."
                }
            )

        # Rule 3:
        # Rating must be between 1 and 5
        if rating < 1 or rating > 5:
            raise ValidationError(
                {
                    "rating": "Rating must be between 1 and 5."
                }
            )

        # Rule 4:
        # One review per booking
        if Review.objects.filter(booking=booking).exists():
            raise ValidationError(
                {
                    "booking": "This booking has already been reviewed."
                }
            )

        with transaction.atomic():

            review = Review.objects.create(
                booking=booking,
                rating=rating,
                review_text=review_text
            )

        return review