from rest_framework import serializers

from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):

    class Meta:
        model=Payment

        fields = "__all__"

        read_only_fields=[
            "payment_status",
            "paid_at",
            "created_at",
            "updated_at",
            "razorpay_order_id",
            "razorpay_payment_id",
            "razorpay_signature",
        ]