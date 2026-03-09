# Standard library imports

# Third-party imports
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

# Local imports
from core.error_codes import SYSTEM, VALIDATION
from core.response import ApiResponse
from core.serializers.auth import UserRegistrationSerializer, VerifyOTPSerializer
from core.services.user import UserService

# Initialize user model
User = get_user_model()


class UserRegistrationView(APIView):
    """
    View for user registration.

    This view handles the creation of new user accounts. It validates the input data,
    creates a new user, and sends an OTP for verification.
    """

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for user registration.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response with success/error message
        """
        data = request.data if isinstance(request.data, dict) else {}

        serializer = UserRegistrationSerializer(data=data, context={"request": request})

        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)
        else:
            UserService.register_user(data)
            return ApiResponse.success().to_response(status_code=status.HTTP_200_OK)


class VerifyOTPView(APIView):
    """
    View for verifying OTP during user registration.

    This view verifies the OTP sent to the user's phone/email during registration
    and activates the user account if the OTP is valid.
    """

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for OTP verification.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response with user data and tokens if successful
        """
        data = request.data if isinstance(request.data, dict) else {}
        serializer = VerifyOTPSerializer(data=data)
        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            result = UserService.verify_user_otp(serializer.validated_data["user_data"])
            return ApiResponse.success(
                data=result,
            ).to_response(status_code=status.HTTP_201_CREATED)

        except Exception as e:
            return ApiResponse.from_exception(
                e,
                error_code=VALIDATION["INVALID_INPUT"],
                error_message="Failed to create user account",
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)


class ResendOTPView(APIView):
    """
    View for resending OTP to the user.

    This view handles requests to resend the OTP to the user's phone/email.
    """

    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for resending OTP.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response indicating success or failure
        """
        identifier = request.data.get("identifier")
        if not identifier:
            return ApiResponse.error(
                error_code=VALIDATION["MISSING_FIELD"],
                error_message="Identifier is required.",
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            result = UserService.resend_otp(identifier)

            if not result.get("success", False):
                return ApiResponse.error(
                    error_code=VALIDATION["INVALID_INPUT"],
                    error_message=result.get("error", "Failed to resend OTP"),
                ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

            return ApiResponse.success().to_response(status_code=status.HTTP_200_OK)

        except Exception as exc:
            return ApiResponse.from_exception(
                exc,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to process OTP request",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
