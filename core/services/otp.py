"""
OTP (One-Time Password) service layer.

This module contains business logic for OTP generation, verification,
and notification handling.
"""

from typing import Any, Dict

from core.utils import generate_otp, get_cached_otp_data, store_otp_in_cache, verify_otp


class OTPService:
    """Service class for handling OTP operations."""

    @staticmethod
    def send_registration_otp(user_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send OTP for user registration.

        Args:
            user_data: User registration data

        Returns:
            dict: Success status
        """
        otp = generate_otp()

        # Store OTP in cache using phone as key if available, otherwise use email
        identifier = user_data.get("phone") or user_data.get("email")
        if not identifier:
            return {"success": False, "error": "No valid identifier found for OTP"}

        store_otp_in_cache(identifier, otp, user_data)

        # Send OTP via SMS if phone is provided
        if user_data.get("phone"):
            # Call external SMS service or notification service
            pass

        return {"success": True}

    @staticmethod
    def resend_otp(phone: str) -> Dict[str, Any]:
        """
        Resend OTP to user's phone.

        Args:
            phone: User phone number

        Returns:
            dict: Success status or error
        """
        # Get existing user data from cache
        cached_data = get_cached_otp_data("otp_" + phone)
        if not cached_data or not cached_data.get("user_data"):
            return {"success": False, "error": "Invalid phone number."}

        user_data = cached_data["user_data"]

        # Generate new OTP
        otp = generate_otp()

        # Store new OTP (this will overwrite the old one)
        store_otp_in_cache(phone, otp, user_data)

        # Call external SMS service or notification service

        return {"success": True}

    @staticmethod
    def send_password_reset_otp(identifier: str, user_id: str) -> Dict[str, Any]:
        """
        Send OTP for password reset.

        Args:
            identifier: User identifier (phone/email/username)
            user_id: User ID

        Returns:
            dict: Success status and token
        """
        import uuid

        otp = generate_otp()
        token = str(uuid.uuid4())

        user_data = {"identifier": identifier, "user_id": user_id}

        store_otp_in_cache(
            identifier, otp, user_data=user_data, key_prefix="reset_", timeout=600
        )

        # Call external SMS service or notification service

        return {"success": True, "token": token}

    @staticmethod
    def verify_password_reset_otp(identifier: str, otp: str) -> Dict[str, Any]:
        """
        Verify password reset OTP.

        Args:
            identifier: User identifier
            otp: OTP code

        Returns:
            dict: Success status and new token
        """
        import uuid

        user_data = verify_otp(identifier, otp, key_prefix="reset_")
        if not user_data:
            return {"success": False, "error": "Invalid or expired OTP"}

        new_token = str(uuid.uuid4())
        store_otp_in_cache(
            new_token, "", user_data=user_data, key_prefix="reset_token_", timeout=600
        )

        return {"success": True, "token": new_token}

    @staticmethod
    def verify_registration_otp(phone: str, otp: str) -> Dict[str, Any]:
        """
        Verify OTP for user registration.

        Args:
            phone: User phone number
            otp: OTP code

        Returns:
            dict: Success status and user data
        """
        user_data = verify_otp(phone, otp)
        if not user_data:
            return {"success": False, "error": "Invalid or expired OTP"}

        # Get cached user data
        cached_data = get_cached_otp_data("otp_" + phone)
        if not cached_data or not cached_data.get("user_data"):
            return {"success": False, "error": "Registration data not found"}

        return {"success": True, "user_data": cached_data["user_data"]}
