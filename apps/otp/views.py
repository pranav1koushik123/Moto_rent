from django.core.exceptions import ValidationError

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import VerifyOTPSerializer,ResendOTPSerializer
from .services import verify_otp,resend_otp
from rest_framework.permissions import AllowAny


class VerifyOTPAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        try:
            verify_otp(
                email=serializer.validated_data["email"],
                otp_code=serializer.validated_data["otp"]
            )

            return Response(
                {
                    "message": "Email verified successfully."
                },
                status=status.HTTP_200_OK
            )

        except ValidationError as e:
            return Response(
                {
                    "error": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )
class ResendOTPAPIView(APIView):
    """
    API to resend OTP to an unverified user.
    """

    def post(self, request):

        serializer = ResendOTPSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        try:
            resend_otp(
                email=serializer.validated_data["email"]
            )

            return Response(
                {
                    "message": "OTP sent successfully."
                },
                status=status.HTTP_200_OK
            )

        except ValidationError as e:

            return Response(
                {
                    "error": e.messages[0]
                },
                status=status.HTTP_400_BAD_REQUEST
            )