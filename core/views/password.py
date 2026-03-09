# Standard library imports

# Third-party imports
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

# Local imports
from core.error_codes import SYSTEM, VALIDATION
from core.response import ApiResponse
from core.serializers.auth import (
    ChangePasswordSerializer,
    RequestPasswordResetSerializer,
    SetNewPasswordSerializer,
    VerifyPasswordResetOTPSerializer,
)
from core.services.user import UserService


class ChangePasswordView(APIView):
    """
    View for changing the user's password.

    This view allows authenticated users to change their password
    by providing their current password and the new password.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for changing password.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response indicating success or failure
        """
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )

        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            # Change the password
            request.user.set_password(serializer.validated_data["new_password"])
            request.user.save()

            return ApiResponse.success().to_response(status_code=status.HTTP_200_OK)

        except Exception as exc:
            return ApiResponse.from_exception(
                exc,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to change password",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class RequestPasswordResetView(APIView):
    """
    View for requesting a password reset.

    This view initiates the password reset process by sending an OTP
    to the user's registered phone number or email.
    """

    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for password reset.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response indicating success or failure
        """
        serializer = RequestPasswordResetSerializer(data=request.data)

        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            # Request password reset
            result = UserService.request_password_reset(
                serializer.validated_data["identifier"]
            )

            if not result.get("success", False):
                return ApiResponse.error(
                    error_code=VALIDATION["INVALID_INPUT"],
                    error_message=result.get(
                        "error", "Failed to process password reset request"
                    ),
                ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

            return ApiResponse.success().to_response(status_code=status.HTTP_200_OK)

        except Exception as exc:
            return ApiResponse.from_exception(
                exc,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to process password reset request",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class VerifyPasswordResetOTPView(APIView):
    """
    View for verifying the password reset OTP.

    This view verifies the OTP sent to the user's phone/email
    and returns a token for setting a new password.
    """

    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for OTP verification.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response with reset token if OTP is valid
        """
        serializer = VerifyPasswordResetOTPSerializer(data=request.data)

        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            # Verify password reset OTP
            result = UserService.verify_password_reset_otp(
                serializer.validated_data["identifier"],
                serializer.validated_data["otp"],
            )

            if not result.get("success", False):
                return ApiResponse.error(
                    error_code=VALIDATION["INVALID_OTP"],
                    error_message=result.get("error", "Invalid or expired OTP"),
                ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

            return ApiResponse.success(
                data={"reset_token": result["token"]}
            ).to_response(status_code=status.HTTP_200_OK)

        except Exception as exc:
            return ApiResponse.from_exception(
                exc,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to verify OTP",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class SetNewPasswordView(APIView):
    """
    View for setting a new password after OTP verification.

    This view allows users to set a new password after they have
    successfully verified the OTP sent to their phone/email.
    """

    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for setting a new password.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response indicating success or failure
        """
        serializer = SetNewPasswordSerializer(data=request.data)

        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            # Set new password
            result = UserService.set_new_password(
                serializer.validated_data["token"],
                serializer.validated_data["new_password"],
            )

            if not result.get("success", False):
                return ApiResponse.error(
                    error_code=VALIDATION["INVALID_TOKEN"],
                    error_message=result.get("error", "Invalid or expired reset token"),
                ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

            return ApiResponse.success().to_response(status_code=status.HTTP_200_OK)

        except Exception as exc:
            return ApiResponse.from_exception(
                exc,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to reset password",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
