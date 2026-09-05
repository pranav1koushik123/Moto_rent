from django.db import models
from apps.bookings.models import Booking

class Review(models.Model):

    review_id = models.AutoField(primary_key=True)

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name="review"
    )

    rating = models.PositiveSmallIntegerField()

    review_text = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Review {self.review_id} - Booking {self.booking.booking_id}"