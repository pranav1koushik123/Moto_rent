from rest_framework import serializers


class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    otp = serializers.CharField(
        max_length=6,
        min_length=6
    )

class ResendOTPSerializer(serializers.Serializer):
    """
    Serializer for requesting a new OTP.
    """

    email = serializers.EmailField()
