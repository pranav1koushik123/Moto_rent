from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.core.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated,AllowAny
from .serializers import RegisterSerializer, LoginSerializer
from .services import login_user

class RegisterAPIView(APIView):
    """
    Register a new user.
    """
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()

            return Response(
                {
                    "message": "User registered successfully.",
                    "user":serializer.data
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
class LoginAPIView(APIView):
    """
    API for user login.
    """
    permission_classes = [AllowAny]
    def post(self, request):

        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            tokens = login_user(
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"],
            )

            return Response(
                {
                    "message": "Login successful.",
                    "access": tokens["access"],
                    "refresh": tokens["refresh"],
                },
                status=status.HTTP_200_OK,
            )

        except ValidationError as e:
            return Response(
                {
                    "error": e.messages[0]
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
class ProfileAPIView(APIView):
    """
    Return the logged-in user's profile.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        return Response(
            {
                "username": user.username,
                "email": user.email,
                "phone_number": user.phone_number,
                "license_number": user.license_number,
                "role": user.role,
                "is_verified": user.is_verified,
            }
        )