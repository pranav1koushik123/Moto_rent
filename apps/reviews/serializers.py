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

    bike_name = serializers.CharField(
        source="booking.bike.name",
        read_only=True
    )

    class Meta:
        model = Review

        fields = [
            "review_id",
            "booking",
            "bike_name",
            "reviewed_by",
            "rating",
            "review_text",
            "created_at",
        ]