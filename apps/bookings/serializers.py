from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):

    class Meta:
        model = Booking

        fields = [
            "booking_id",
            "user",
            "bike",
            "rented_at",
            "expected_return",
            "actual_return",
            "booking_status",
            "fine_amount",
            "total_amount",
            "created_at",
        ]

        read_only_fields = [
            "booking_id",
            "user",
            "actual_return",
            "booking_status",
            "fine_amount",
            "total_amount",
            "created_at",
        ]

        def validate(self, attrs):

            rented_at = attrs.get("rented_at")
            expected_return = attrs.get("expected_return")

            if expected_return <= rented_at:
                raise serializers.ValidationError(
                    {
                        "expected_return":
                        "Expected return must be after rented time."
                    }
                )

            return attrs