from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Bike
from .serializers import BikeSerializer

from apps.reviews.models import Review
from apps.reviews.serializers import BikeReviewSerializer
from drf_spectacular.utils import extend_schema_view, extend_schema
from rest_framework.permissions import IsAuthenticated
from .permissions import IsAdminOrReadOnly


@extend_schema_view(
    list=extend_schema(
        summary="List all bikes",
        description="Returns a list of bikes available in the system."
    ),
    retrieve=extend_schema(
        summary="Get bike details",
        description="Returns detailed information about a specific bike."
    ),
    create=extend_schema(
        summary="Create a bike",
        description="Creates a new bike in the rental system."
    ),
    update=extend_schema(
        summary="Update a bike",
        description="Updates all fields of an existing bike."
    ),
    partial_update=extend_schema(
        summary="Partially update a bike",
        description="Updates selected fields of an existing bike."
    ),
    destroy=extend_schema(
        summary="Delete a bike",
        description="Deletes a bike from the rental system."
    ),
)


class BikeViewSet(viewsets.ModelViewSet):
    queryset = Bike.objects.all()
    serializer_class = BikeSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReadOnly]
    

    @action(
        detail=True,
        methods=["get"],
        url_path="reviews"
    )
    def reviews(self, request, pk=None):
        """
        Get all reviews for a specific bike.
        """

        bike = self.get_object()

        reviews = Review.objects.filter(
            booking__bike=bike
        ).select_related(
            "booking",
            "booking__user",
            "booking__bike"
        )

        serializer = BikeReviewSerializer(
            reviews,
            many=True
        )

        return Response(serializer.data)