
# Create your models here.
from django.db import models


class Bike(models.Model):

    class BikeStatus(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        BOOKED = "BOOKED", "Booked"
        MAINTENANCE = "MAINTENANCE", "Maintenance"
        SOLD = "SOLD", "Sold"

    name = models.CharField(max_length=100)

    brand = models.CharField(max_length=50)

    model = models.CharField(max_length=50)

    bike_number = models.CharField(
        max_length=20,
        unique=True
    )

    rent_per_hour = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=BikeStatus.choices,
        default=BikeStatus.AVAILABLE
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    image = models.ImageField(
        upload_to="bikes/",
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
        return f"{self.name} ({self.bike_number})"