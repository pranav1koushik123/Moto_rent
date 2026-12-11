
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.mixins import (
    ListModelMixin,
    RetrieveModelMixin,
    CreateModelMixin,
)
from rest_framework.viewsets import GenericViewSet

from .models import Review
from .serializers import (
    ReviewCreateSerializer,
    ReviewDetailSerializer,
)
from .services import ReviewService


class ReviewViewSet(
    ListModelMixin,
    RetrieveModelMixin,
    CreateModelMixin,
    GenericViewSet
):
    serializer_class = ReviewCreateSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Review.objects.select_related(
            "booking",
            "booking__user",
            "booking__bike"
        )

        # Admin can see every customer's review.
        if self.request.user.is_staff:
            return queryset.order_by("-created_at")

        # Customers can see only their own reviews.
        return queryset.filter(
            booking__user=self.request.user
        ).order_by("-created_at")

    def get_serializer_class(self):
        if self.action in ["list", "retrieve"]:
            return ReviewDetailSerializer

        return ReviewCreateSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        review = ReviewService.create_review(
            user=request.user,
            validated_data=serializer.validated_data
        )

        response_serializer = ReviewDetailSerializer(review)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )
