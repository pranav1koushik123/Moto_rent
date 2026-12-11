
from rest_framework import serializers

from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):

    customer_name = serializers.CharField(
        source="booking.user.username",
        read_only=True
    )

    customer_email = serializers.EmailField(
        source="booking.user.email",
        read_only=True
    )

    booking_id = serializers.IntegerField(
        source="booking.booking_id",
        read_only=True
    )

    bike_name = serializers.CharField(
        source="booking.bike.name",
        read_only=True
    )

    class Meta:
        model = Payment

        fields = [
            "id",
            "booking",
            "booking_id",
            "customer_name",
            "customer_email",
            "bike_name",
            "amount",
            "payment_method",
            "payment_status",
            "razorpay_order_id",
            "razorpay_payment_id",
            "razorpay_signature",
            "paid_at",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "payment_status",
            "paid_at",
            "created_at",
            "updated_at",
            "razorpay_order_id",
            "razorpay_payment_id",
            "razorpay_signature",
            "customer_name",
            "customer_email",
            "booking_id",
            "bike_name",
        ]