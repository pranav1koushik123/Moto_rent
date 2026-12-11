
import secrets
from datetime import timedelta

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError

from apps.accounts.models import User
from .models import OTP


def generate_otp():
    """Generate a secure 6-digit OTP."""
    return str(secrets.randbelow(900000) + 100000)


def get_otp_expiry():
    """OTP expires after 5 minutes."""
    return timezone.now() + timedelta(minutes=5)


def create_otp(user, purpose=OTP.Purpose.REGISTRATION):
    """Invalidate previous unused OTPs of the same purpose."""

    OTP.objects.filter(
        user=user,
        purpose=purpose,
        is_used=False
    ).update(is_used=True)

    return OTP.objects.create(
        user=user,
        otp_code=generate_otp(),
        purpose=purpose,
        expires_at=get_otp_expiry()
    )


def send_test_email():
    """Test SMTP configuration."""

    send_mail(
        subject="Bike Rental System - Email Test",
        message="Your Django email configuration is working.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[settings.EMAIL_HOST_USER],
        fail_silently=False,
    )


def send_otp_email(user, otp):
    """Send registration verification OTP."""

    subject = "Bike Rental System - Email Verification"

    message = (
        f"Hello {user.username},\n\n"
        f"Your OTP for email verification is: {otp.otp_code}\n\n"
        f"This OTP is valid for 5 minutes.\n\n"
        f"If you did not request this OTP, ignore this email.\n\n"
        f"Bike Rental Team"
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def send_password_reset_email(user, otp):
    """Send password reset OTP."""

    subject = "RideOn - Password Reset OTP"

    message = (
        f"Hello {user.username},\n\n"
        f"Your password reset OTP is: {otp.otp_code}\n\n"
        f"This OTP is valid for 5 minutes.\n\n"
        f"If you did not request a password reset, ignore this email.\n\n"
        f"RideOn Bike Rental Team"
    )

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )


def verify_otp(email, otp_code):
    """
    Verify registration OTP and activate the account.
    """

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        raise ValidationError("User not found.")

    try:
        otp = OTP.objects.filter(
            user=user,
            purpose=OTP.Purpose.REGISTRATION,
            is_used=False
        ).latest("created_at")

    except OTP.DoesNotExist:
        raise ValidationError("No active registration OTP found.")

    if otp.expires_at < timezone.now():
        raise ValidationError("OTP has expired.")

    if otp.otp_code != otp_code:
        raise ValidationError("Invalid OTP.")

    with transaction.atomic():
        otp.is_used = True
        otp.save(update_fields=["is_used"])

        user.is_verified = True
        user.save(update_fields=["is_verified"])

    return user


def resend_otp(email):
    """Resend registration OTP."""

    try:
        user = User.objects.get(email=email)

    except User.DoesNotExist:
        raise ValidationError("User not found.")

    if user.is_verified:
        raise ValidationError("User is already verified.")

    otp = create_otp(
        user,
        purpose=OTP.Purpose.REGISTRATION
    )

    send_otp_email(user, otp)

    return user
