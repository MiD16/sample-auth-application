from .authentication import LogoutView, TokenRefreshView, TokenVerifyView, UserLoginView
from .password import (
    ChangePasswordView,
    RequestPasswordResetView,
    SetNewPasswordView,
    VerifyPasswordResetOTPView,
)
from .registration import ResendOTPView, UserRegistrationView, VerifyOTPView

# This makes the views available at the package level
# So you can still import them like: from core.views import UserRegistrationView, etc.
__all__ = [
    # Registration
    "UserRegistrationView",
    "VerifyOTPView",
    "ResendOTPView",
    # Authentication
    "UserLoginView",
    "TokenRefreshView",
    "TokenVerifyView",
    "LogoutView",
    # Password management
    "ChangePasswordView",
    "RequestPasswordResetView",
    "VerifyPasswordResetOTPView",
    "SetNewPasswordView",
]
