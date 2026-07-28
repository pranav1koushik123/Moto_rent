from rest_framework import serializers
from .models import User
from .services import register_user


class RegisterSerializer(serializers.ModelSerializer):

    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User

        fields = [
            "username",
            "email",
            "password",
            "confirm_password",
            "phone_number",
            "license_number",
        ]

        extra_kwargs = {
            "password": {
                "write_only": True
            }
        }

    def validate(self, attrs):
        password = attrs.get("password")
        confirm_password = attrs.get("confirm_password")

        if password != confirm_password:
            raise serializers.ValidationError(
                {
                    "confirm_password": "Passwords do not match."
                }
            )

        return attrs

    def create(self, validated_data):
        # Remove confirm_password because it is not a model field
        validated_data.pop("confirm_password")

        # Delegate user registration to the service layer
        return register_user(validated_data)
class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    """

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True
    )