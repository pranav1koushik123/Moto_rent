from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from .models import Booking
from .serializers import BookingSerializer
from .services import BookingService


class BookingViewSet(ModelViewSet):

    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        booking = BookingService.create_booking(
            user=request.user,
            validated_data=serializer.validated_data
        )

        response_serializer = self.get_serializer(booking)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )