
from rest_framework import serializers
from .models import Review


class ReviewCreateSerializer(serializers.ModelSerializer):
    rating = serializers.IntegerField(
        min_value=1,
        max_value=5
    )

    class Meta:
        model = Review
        fields = [
            "booking",
            "rating",
            "review_text",
        ]


class BikeReviewSerializer(serializers.ModelSerializer):
    reviewed_by = serializers.CharField(
        source="booking.user.username",
        read_only=True
    )

    class Meta:
        model = Review
        fields = [
            "review_id",
            "reviewed_by",
            "rating",
            "review_text",
            "created_at",
        ]


class ReviewDetailSerializer(serializers.ModelSerializer):
    reviewed_by = serializers.CharField(
        source="booking.user.username",
        read_only=True
    )

    customer_email = serializers.EmailField(
        source="booking.user.email",
        read_only=True
    )

    bike_name = serializers.CharField(
        source="booking.bike.name",
        read_only=True
    )

    booking_id = serializers.IntegerField(
        source="booking.booking_id",
        read_only=True
    )

    class Meta:
        model = Review
        fields = [
            "review_id",
            "booking",
            "booking_id",
            "bike_name",
            "reviewed_by",
            "customer_email",
            "rating",
            "review_text",
            "created_at",
        ]
