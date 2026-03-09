"""
Authentication service layer.

This module contains business logic for authentication operations,
moving it out of serializers and views to maintain separation of concerns.
"""

from django.contrib.auth.hashers import check_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from core.models import User

from .otp import OTPService


class AuthenticationService:
    """Service class for handling authentication business logic."""

    @staticmethod
    def validate_login_credentials(identifier, password):
        """
        Validate user login credentials.

        Args:
            identifier: User identifier (email, phone, or username)
            password: User password

        Returns:
            User: Authenticated user instance

        Raises:
            ValidationError: If authentication fails
        """
        # This will be handled by the auth backend and TokenObtainPairSerializer
        # The actual validation logic is in the IdentifierAuthBackend
        pass

    @staticmethod
    def create_user_token(user):
        """
        Create JWT token with custom claims for user.

        Args:
            user: User instance

        Returns:
            dict: Token data with custom claims
        """
        # Create token using the serializer's get_token method
        token = TokenObtainPairSerializer.get_token(user)

        # Add custom claims
        token_data = {
            "access": str(token.access_token),
            "refresh": str(token),
        }

        # Add user permissions to token data
        if hasattr(user, "get_all_permissions"):
            token_data["permissions"] = list(user.get_all_permissions())

        # Add user groups to token data
        if hasattr(user, "groups"):
            token_data["groups"] = list(user.groups.values_list("name", flat=True))

        return token_data

    @staticmethod
    def get_user_response_data(user):
        """
        Get user data for API response.

        Args:
            user: User instance

        Returns:
            dict: User data for response
        """
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
        }

    @staticmethod
    def validate_registration_otp(phone: str, otp: str):
        """
        Validate OTP for user registration.

        Args:
            phone: User phone number
            otp: OTP code

        Returns:
            dict: User data if OTP is valid

        Raises:
            ValidationError: If OTP is invalid or expired
        """
        user_data = OTPService.verify_registration_otp(phone, otp)
        if not user_data["success"]:
            from rest_framework import serializers

            raise serializers.ValidationError(user_data["error"])

        return user_data["user_data"]

    @staticmethod
    def validate_password_reset_otp(identifier: str, otp: str):
        """
        Validate OTP for password reset.

        Args:
            identifier: User identifier
            otp: OTP code

        Returns:
            dict: User data if OTP is valid

        Raises:
            ValidationError: If OTP is invalid or expired
        """
        user_data = OTPService.verify_password_reset_otp(identifier, otp)
        if not user_data["success"]:
            from rest_framework import serializers

            raise serializers.ValidationError(user_data["error"])

        return user_data

    @staticmethod
    def validate_password_change(user, old_password):
        """
        Validate old password for password change.

        Args:
            user: User instance
            old_password: Old password to validate

        Raises:
            ValidationError: If old password is incorrect
        """
        if not check_password(old_password, user.password):
            from rest_framework import serializers

            raise serializers.ValidationError("Old password is not correct.")

    @staticmethod
    def find_user_by_identifier(identifier):
        """
        Find user by any identifier (email, phone, username).

        Args:
            identifier: User identifier

        Returns:
            User: User instance if found

        Raises:
            ValidationError: If user not found
        """
        from django.db.models import Q

        try:
            user = User.objects.get(
                Q(phone=identifier) | Q(email=identifier) | Q(username=identifier)
            )
            return user
        except User.DoesNotExist:
            from rest_framework import serializers

            raise serializers.ValidationError("No user found with this identifier")
