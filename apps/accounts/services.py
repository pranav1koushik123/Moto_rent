from .models import User
from apps.otp.services import create_otp, send_otp_email
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError

from rest_framework_simplejwt.tokens import RefreshToken


def register_user(validated_data):
    """
    Register a new user, create an OTP,
    send the OTP email, and return the user.
    """

    # Create user
    user = User.objects.create_user(**validated_data)

    # Generate OTP
    otp = create_otp(user)

    # Send OTP email
    send_otp_email(user, otp)

    return user
def login_user(email, password):
    """
    Authenticate a user and generate JWT tokens.
    """

    # Step 1: Find the user
    try:
        user = User.objects.get(email=email)

    except User.DoesNotExist:
        raise ValidationError("Invalid email or password.")

    # Step 2: Check if the email is verified
    if not user.is_verified:
        raise ValidationError("Please verify your email before logging in.")

    # Step 3: Authenticate the user
    authenticated_user = authenticate(
        username=user.username,
        password=password
    )

    if authenticated_user is None:
        raise ValidationError("Invalid email or password.")

    # Step 4: Generate JWT tokens
    refresh = RefreshToken.for_user(authenticated_user)

    return {
        "user": authenticated_user,
        "access": str(refresh.access_token),
        "refresh": str(refresh),
    }