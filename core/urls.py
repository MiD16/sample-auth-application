from django.urls import include, path
from rest_framework.routers import DefaultRouter

from core.views import (
    ChangePasswordView,
    LogoutView,
    RequestPasswordResetView,
    ResendOTPView,
    SetNewPasswordView,
    TokenRefreshView,
    TokenVerifyView,
    UserLoginView,
    UserRegistrationView,
    VerifyOTPView,
    VerifyPasswordResetOTPView,
)

# Create router for ViewSet URLs
router = DefaultRouter()


# Authentication URL patterns
auth_urlpatterns = [
    path("login/", UserLoginView.as_view(), name="login"),
    path("register/", UserRegistrationView.as_view(), name="register"),
    path("verify-otp/", VerifyOTPView.as_view(), name="verify-otp"),
    path("resend-otp/", ResendOTPView.as_view(), name="resend-otp"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("token/verify/", TokenVerifyView.as_view(), name="token-verify"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("change-password/", ChangePasswordView.as_view(), name="change-password"),
    path(
        "request-password-reset/",
        RequestPasswordResetView.as_view(),
        name="request-password-reset",
    ),
    path(
        "verify-password-reset-otp/",
        VerifyPasswordResetOTPView.as_view(),
        name="verify-password-reset-otp",
    ),
    path("reset-password/", SetNewPasswordView.as_view(), name="reset-password"),
]

urlpatterns = [
    # Authentication URLs
    path("auth/", include(auth_urlpatterns)),
    path("", include(router.urls)),
]
