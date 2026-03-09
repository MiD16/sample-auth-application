# Standard library imports

# Third-party imports
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from rest_framework_simplejwt.views import TokenObtainPairView

# Local imports
from core.backends import RedisTokenBlacklist
from core.error_codes import SYSTEM, VALIDATION
from core.response import ApiResponse
from core.serializers.auth import UserLoginSerializer


class UserLoginView(TokenObtainPairView):
    """
    Custom login view that extends TokenObtainPairView.

    This view allows users to log in using multiple identifiers (email, phone, or username)
    and returns JWT tokens upon successful authentication.
    """

    serializer_class = UserLoginSerializer
    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for user login.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response with user data and JWT tokens
        """
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_INPUT"], error_message=serializer.errors
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            # Get the authenticated user from the serializer
            user = serializer.user

            # Set request.user to the authenticated user for the audit log
            request.user = user

            return ApiResponse.success(
                data={
                    "user": {
                        "id": user.id,
                        "phone": str(user.phone) if user.phone else None,
                        "email": user.email,
                        "name": user.name,
                        "username": user.username,
                    },
                    "access_token": serializer.validated_data["access"],
                    "refresh_token": serializer.validated_data["refresh"],
                },
            ).to_response(status_code=status.HTTP_200_OK)

        except Exception as exc:
            return ApiResponse.from_exception(
                exc, error_code=SYSTEM["INTERNAL_ERROR"], error_message="Login failed"
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TokenRefreshView(APIView):
    """
    Custom token refresh view.

    This view refreshes an access token using a valid refresh token.
    It also checks if the refresh token has been blacklisted.
    """

    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for token refresh.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response with new access token
        """
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return ApiResponse.error(
                error_code=VALIDATION["MISSING_FIELD"],
                error_message="Refresh token is required.",
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            refresh = RefreshToken(refresh_token)

            # Check if refresh token is blacklisted
            refresh_blacklist = RedisTokenBlacklist(refresh)
            refresh_blacklist.check_blacklist()

            # If we get here, token is valid and not blacklisted
            access_token = str(refresh.access_token)

            return ApiResponse.success(
                data={
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                }
            ).to_response(status_code=status.HTTP_200_OK)

        except TokenError as e:
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_TOKEN"],
                error_message="Invalid or expired refresh token.",
            ).to_response(status_code=status.HTTP_401_UNAUTHORIZED)

        except Exception as e:
            return ApiResponse.from_exception(
                e,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to refresh token",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class TokenVerifyView(APIView):
    """
    Custom token verify view.

    This view verifies the validity of a JWT token and returns user information
    if the token is valid.
    """

    permission_classes = []

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for token verification.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response with user data if token is valid
        """
        token = request.data.get("token")

        if not token:
            return ApiResponse.error(
                error_code=VALIDATION["MISSING_FIELD"],
                error_message="Token is required.",
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            # Try to get user from token
            from django.contrib.auth import get_user_model
            from rest_framework_simplejwt.tokens import AccessToken

            User = get_user_model()
            access_token = AccessToken(token)
            user_id = access_token["user_id"]
            user = User.objects.get(id=user_id)

            # Set request.user to the authenticated user for the audit log
            request.user = user

            return ApiResponse.success(
                data={
                    "user": {
                        "id": user.id,
                        "phone": str(user.phone) if user.phone else None,
                        "email": user.email,
                        "name": user.name,
                        "username": user.username,
                    }
                }
            ).to_response(status_code=status.HTTP_200_OK)

        except Exception as e:
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_TOKEN"],
                error_message="Invalid or expired token.",
            ).to_response(status_code=status.HTTP_401_UNAUTHORIZED)


class LogoutView(APIView):
    """
    Logout view.

    This view blacklists the provided refresh token to prevent further use.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """
        Handle POST request for user logout.

        Args:
            request: The HTTP request object

        Returns:
            Response: API response indicating success or failure
        """
        refresh_token = request.data.get("refresh_token")

        if not refresh_token:
            return ApiResponse.error(
                error_code=VALIDATION["MISSING_FIELD"],
                error_message="Refresh token is required.",
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        try:
            refresh = RefreshToken(refresh_token)

            # Get and blacklist the access token
            access_token = request.auth
            if access_token:
                access_blacklist = RedisTokenBlacklist(access_token)
                access_blacklist.blacklist()

            # Blacklist the refresh token
            refresh_blacklist = RedisTokenBlacklist(refresh)
            refresh_blacklist.blacklist()

            return ApiResponse.success().to_response(status_code=status.HTTP_200_OK)

        except TokenError as e:
            return ApiResponse.error(
                error_code=VALIDATION["INVALID_TOKEN"],
                error_message="Invalid refresh token.",
            ).to_response(status_code=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return ApiResponse.from_exception(
                e,
                error_code=SYSTEM["INTERNAL_ERROR"],
                error_message="Failed to process logout",
            ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
