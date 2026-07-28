import secrets
from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from apps.accounts.models import User


from .models import OTP


def generate_otp():
    """
    Generate a secure 6-digit OTP.
    """
    return str(secrets.randbelow(900000) + 100000)


def get_otp_expiry():
    """
    Return the OTP expiry time (5 minutes from now).
    """
    return timezone.now() + timedelta(minutes=5)


def create_otp(user):
    """
    Invalidate previous unused OTPs and create a new OTP.
    """

    # Mark previous OTPs as used
    OTP.objects.filter(
        user=user,
        is_used=False
    ).update(is_used=True)

    # Create a new OTP
    otp = OTP.objects.create(
        user=user,
        otp_code=generate_otp(),
        expires_at=get_otp_expiry()
    )

    return otp


def send_test_email():
    """
    Send a test email to verify SMTP configuration.
    """

    send_mail(
        subject="Bike Rental System - Email Test",
        message="Congratulations! Your Django email configuration is working successfully.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[settings.EMAIL_HOST_USER],
        fail_silently=False,
    )


def send_otp_email(user, otp):
    """
    Send the OTP to the user's email.
    """

    subject = "Bike Rental System - Email Verification"

    message = (
        f"Hello {user.username},\n\n"
        f"Your OTP for email verification is: {otp.otp_code}\n\n"
        f"This OTP is valid for 5 minutes.\n\n"
        f"If you did not request this OTP, please ignore this email.\n\n"
        f"Thank you,\n"
        f"Bike Rental Team"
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
    Verify the user's OTP and activate the account.

    Steps:
    1. Find the user.
    2. Find the latest unused OTP.
    3. Check if the OTP has expired.
    4. Compare the OTP.
    5. Mark the OTP as used.
    6. Mark the user as verified.
    """

    # Find the user
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        raise ValidationError("User not found.")

    # Find the latest unused OTP
    try:
        otp = (
            OTP.objects
            .filter(
                user=user,
                is_used=False
            )
            .latest("created_at")
        )
    except OTP.DoesNotExist:
        raise ValidationError("No active OTP found.")

    # Check OTP expiry
    if otp.expires_at < timezone.now():
        raise ValidationError("OTP has expired.")

    # Verify OTP
    if otp.otp_code != otp_code:
        raise ValidationError("Invalid OTP.")

    # Update database atomically
    with transaction.atomic():

        otp.is_used = True
        otp.save(update_fields=["is_used"])

        user.is_verified = True
        user.save(update_fields=["is_verified"])

    return user
def resend_otp(email):
    """
    Generate and send a new OTP to an unverified user.
    """

    # Find the user
    try:
        user = User.objects.get(email=email)

    except User.DoesNotExist:
        raise ValidationError("User not found.")

    # Check if already verified
    if user.is_verified:
        raise ValidationError("User is already verified.")

    # Generate a new OTP
    otp = create_otp(user)

    # Send email
    send_otp_email(user, otp)

    return user