
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .password_reset_serializers import (
    ForgotPasswordSerializer,
    VerifyResetOTPSerializer,
    ResetPasswordSerializer
)

from .password_reset_services import (
    request_password_reset,
    verify_password_reset_otp,
    reset_user_password
)


class ForgotPasswordAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ForgotPasswordSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        request_password_reset(
            email=serializer.validated_data["email"]
        )

        return Response(
            {
                "message": (
                    "If an eligible account exists for this email, "
                    "a password reset OTP has been sent."
                )
            },
            status=status.HTTP_200_OK
        )


class VerifyResetOTPAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = VerifyResetOTPSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        reset_token = verify_password_reset_otp(
            email=serializer.validated_data["email"],
            otp_code=serializer.validated_data["otp"]
        )

        return Response(
            {
                "message": "OTP verified successfully.",
                "reset_token": reset_token
            },
            status=status.HTTP_200_OK
        )


class ResetPasswordAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ResetPasswordSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        reset_user_password(
            reset_token=serializer.validated_data["reset_token"],
            new_password=serializer.validated_data["new_password"]
        )

        return Response(
            {
                "message": "Password reset successfully. You can now log in."
            },
            status=status.HTTP_200_OK
        )
