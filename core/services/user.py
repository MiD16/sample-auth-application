"""
User service layer.

This module contains business logic for user operations including
registration, authentication, and password management.
"""

from typing import Any, Dict

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from core.models import User

from .otp import OTPService

User = get_user_model()


class UserService:
    """Service class for handling user operations."""

    @staticmethod
    def validate_registration_data(data):
        """
        Validate registration data according to business rules.

        Args:
            data: Dictionary containing registration data

        Returns:
            dict: Validated data

        Raises:
            ValidationError: If validation fails
        """
        # Convert empty strings to None for unique fields to prevent DB constraint violations
        for field in ["phone", "email", "username"]:
            if field in data and data[field] == "":
                data[field] = None

        # Check that at least one identifier field is provided
        fields_to_check = ["phone", "email", "username"]
        is_one_present = any(
            field in data and data[field] is not None for field in fields_to_check
        )

        if not is_one_present:
            raise serializers.ValidationError(
                "You must provide at least one of the following fields: 'phone', 'email', or 'username'."
            )

        # Check for existing users with same identifiers
        UserService._check_existing_user(data)

        return data

    @staticmethod
    def _check_existing_user(data):
        """
        Check if user with given identifiers already exists.

        Args:
            data: Dictionary containing user identifiers

        Raises:
            ValidationError: If user already exists
        """
        # Check phone
        phone = data.get("phone")
        if phone and User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError(
                {"phone": "A user with this phone number already exists."}
            )

        # Check email
        email = data.get("email")
        if email and User.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                {"email": "A user with this email already exists."}
            )

        # Check username
        username = data.get("username")
        if username and User.objects.filter(username=username).exists():
            raise serializers.ValidationError(
                {"username": "A user with this username already exists."}
            )

    @staticmethod
    def register_user(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle user registration logic.

        Args:
            data: User registration data

        Returns:
            dict: Success status
        """
        validated_data = UserService.validate_registration_data(data)
        user_data = {
            "phone": validated_data.get("phone"),
            "email": validated_data.get("email"),
            "username": validated_data.get("username"),
            "name": validated_data.get("name"),
            "password": validated_data["password"],
        }

        return OTPService.send_registration_otp(user_data)

    @staticmethod
    def verify_user_otp(user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verify user OTP, create user account, and add to APIUser group.

        Args:
            user_data: Cached user data from OTP verification

        Returns:
            dict: User data and tokens
        """
        # Create user
        user = UserService.create_user(user_data)

        # Add user to APIUser group if it exists
        UserService._add_user_to_api_group(user)

        # Clean up cached OTP data after successful user creation
        phone = user_data.get("phone")
        if phone:
            from core.utils.otp import delete_cached_otp_data

            cache_key = f"otp_{phone}"
            delete_cached_otp_data(cache_key)

        # Generate tokens
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)

        return {
            "user": {
                "id": user.id,
                "phone": str(user.phone) if user.phone else None,
                "email": user.email,
                "name": user.name,
            },
            "access_token": access_token,
            "refresh_token": refresh_token,
        }

    @staticmethod
    def create_user(data):
        """
        Create a new user with validated data.

        Args:
            data: Validated registration data

        Returns:
            User: Created user instance
        """
        with transaction.atomic():
            user = User.objects.create_user(
                phone=data.get("phone"),
                email=data.get("email"),
                username=data.get("username"),
                name=data.get("name"),
                password=data["password"],
                is_phone_verified=True,
            )
            return user

    @staticmethod
    def resend_otp(phone: str) -> Dict[str, Any]:
        """
        Resend OTP to user's phone.

        Args:
            phone: User phone number

        Returns:
            dict: Success status or error
        """
        return OTPService.resend_otp(phone)

    @staticmethod
    def request_password_reset(identifier: str) -> Dict[str, Any]:
        """
        Handle password reset request.

        Args:
            identifier: User identifier

        Returns:
            dict: Success status or error
        """
        from django.db.models import Q

        try:
            user = User.objects.get(
                Q(phone=identifier) | Q(email=identifier) | Q(username=identifier)
            )
        except User.DoesNotExist:
            return {"success": False, "error": "User not found"}

        return OTPService.send_password_reset_otp(identifier, str(user.id))

    @staticmethod
    def verify_password_reset_otp(identifier: str, otp: str) -> Dict[str, Any]:
        """
        Verify password reset OTP.

        Args:
            identifier: User identifier
            otp: OTP code

        Returns:
            dict: Success status and token
        """
        return OTPService.verify_password_reset_otp(identifier, otp)

    @staticmethod
    def set_new_password(token: str, new_password: str) -> Dict[str, Any]:
        """
        Set new password using reset token.

        Args:
            token: Reset token
            new_password: New password

        Returns:
            dict: Success status or error
        """
        from core.utils import delete_cached_otp_data, get_cached_otp_data

        user_data = get_cached_otp_data(f"reset_token_{token}")
        if not user_data or "user_id" not in user_data.get("user_data"):
            return {"success": False, "error": "Invalid or expired token"}

        try:
            user = User.objects.get(id=user_data.get("user_data")["user_id"])
            user.set_password(new_password)
            user.save()
            delete_cached_otp_data(f"reset_token_{token}")
            return {"success": True}
        except User.DoesNotExist:
            return {"success": False, "error": "User not found"}

    @staticmethod
    def _add_user_to_api_group(user):
        """
        Add user to APIUser group if it exists.

        Args:
            user: User instance
        """
        try:
            api_user_group = Group.objects.get(name="APIUser")
            user.groups.add(api_user_group)
            user.save()
        except Group.DoesNotExist:
            # If group doesn't exist, it will be created when seeder runs
            pass
