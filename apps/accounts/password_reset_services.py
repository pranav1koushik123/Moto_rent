
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from rest_framework.exceptions import ValidationError as DRFValidationError

from apps.accounts.models import User
from apps.otp.models import OTP
from apps.otp.services import (
    create_otp,
    send_password_reset_email
)


RESET_TOKEN_SALT = "rideon-password-reset"
RESET_TOKEN_MAX_AGE = 300


def request_password_reset(email):
    """
    Generate and email a password-reset OTP.
    """

    try:
        user = User.objects.get(
            email=email,
            is_verified=True
        )
    except User.DoesNotExist:
        # Do not reveal whether an email exists.
        return

    otp = create_otp(
        user,
        purpose=OTP.Purpose.PASSWORD_RESET
    )

    send_password_reset_email(user, otp)


def verify_password_reset_otp(email, otp_code):
    """
    Verify reset OTP and issue a temporary reset token.
    The OTP remains unused until the password is actually changed.
    """

    try:
        user = User.objects.get(
            email=email,
            is_verified=True
        )
    except User.DoesNotExist:
        raise DRFValidationError("Invalid email or OTP.")

    try:
        otp = OTP.objects.filter(
            user=user,
            purpose=OTP.Purpose.PASSWORD_RESET,
            is_used=False
        ).latest("created_at")

    except OTP.DoesNotExist:
        raise DRFValidationError("No active password reset OTP found.")

    if otp.expires_at <= timezone.now():
        raise DRFValidationError("OTP has expired. Request a new OTP.")

    if otp.otp_code != otp_code:
        raise DRFValidationError("Invalid OTP.")

    reset_token = signing.dumps(
        {
            "user_id": user.pk,
            "otp_id": otp.pk
        },
        salt=RESET_TOKEN_SALT
    )

    return reset_token


def reset_user_password(reset_token, new_password):
    """
    Validate the temporary token and securely update the password.
    """

    try:
        payload = signing.loads(
            reset_token,
            salt=RESET_TOKEN_SALT,
            max_age=RESET_TOKEN_MAX_AGE
        )

    except signing.SignatureExpired:
        raise DRFValidationError(
            "Password reset session expired. Please request a new OTP."
        )

    except signing.BadSignature:
        raise DRFValidationError(
            "Invalid password reset token."
        )

    try:
        with transaction.atomic():

            otp = OTP.objects.select_for_update().select_related(
                "user"
            ).get(
                pk=payload["otp_id"],
                user_id=payload["user_id"],
                purpose=OTP.Purpose.PASSWORD_RESET,
                is_used=False
            )

            if otp.expires_at <= timezone.now():
                raise DRFValidationError(
                    "OTP has expired. Please request a new OTP."
                )

            user = User.objects.select_for_update().get(
                pk=payload["user_id"]
            )

            try:
                validate_password(new_password, user=user)
            except ValidationError as error:
                raise DRFValidationError({
                    "new_password": error.messages
                })

            user.set_password(new_password)
            user.save(update_fields=["password"])

            otp.is_used = True
            otp.save(update_fields=["is_used"])

    except OTP.DoesNotExist:
        raise DRFValidationError(
            "This password reset OTP has already been used or is invalid."
        )

    return user
