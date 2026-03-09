"""
User serializers.

This module contains serializers for user operations.
"""

from rest_framework import serializers

from core.models import User
from core.services.user import UserService

class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(
        write_only=True, required=True, style={"input_type": "password"}
    )
    otp = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ("phone", "email", "username", "name", "password", "otp")

    def validate(self, data):
        """
        Validate registration data using service layer.
        """
        return UserService.validate_registration_data(data)
