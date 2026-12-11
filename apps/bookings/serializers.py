
from rest_framework import serializers
from .models import Booking


class BookingSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source="user.username",
        read_only=True
    )

    customer_email = serializers.EmailField(
        source="user.email",
        read_only=True
    )

    bike_name = serializers.CharField(
        source="bike.name",
        read_only=True
    )

    bike_number = serializers.CharField(
        source="bike.bike_number",
        read_only=True
    )

    class Meta:
        model = Booking

        fields = [
            "booking_id",
            "user",
            "customer_name",
            "customer_email",
            "bike",
            "bike_name",
            "bike_number",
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

        rented_at = attrs.get(
            "rented_at",
            getattr(self.instance, "rented_at", None)
        )

        expected_return = attrs.get(
            "expected_return",
            getattr(self.instance, "expected_return", None)
        )

        if rented_at and expected_return:
            if expected_return <= rented_at:
                raise serializers.ValidationError({
                    "expected_return":
                    "Expected return must be after rented time."
                })

        return attrs
