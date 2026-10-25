from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from drf_spectacular.utils import extend_schema_view, extend_schema

from .models import Review
from .serializers import (
    ReviewCreateSerializer,
    ReviewDetailSerializer,
)
from rest_framework.mixins import (
    ListModelMixin,
    RetrieveModelMixin,
    CreateModelMixin,
)
from rest_framework.viewsets import GenericViewSet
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
        return Review.objects.filter(
            booking__user=self.request.user
        )

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        review = ReviewService.create_review(
            user=request.user,
            validated_data=serializer.validated_data
        )

        response_serializer = ReviewDetailSerializer(
            review
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )