from typing import Any, Dict, Optional

from rest_framework import status
from rest_framework.exceptions import APIException


class BaseAPIException(APIException):
    """Base class for all API exceptions with custom error codes."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "error"
    default_detail = "An error occurred."

    def __init__(
        self,
        detail: Optional[str] = None,
        code: Optional[str] = None,
        status_code: Optional[int] = None,
        extra_data: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize the exception.

        Args:
            detail: Human-readable error description
            code: Machine-readable error code
            status_code: HTTP status code
            extra_data: Additional error context
        """
        self.detail = detail or self.default_detail
        self.code = code or self.default_code
        self.status_code = status_code or self.status_code
        self.extra_data = extra_data or {}

        super().__init__(detail=self.detail, code=self.code)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to a dictionary for JSON response."""
        error_dict = {"code": self.code, "message": str(self.detail), **self.extra_data}

        # Only include stack trace in debug mode
        if hasattr(self, "exc_info") and __debug__:
            import traceback

            error_dict["stack_trace"] = "".join(
                traceback.format_exception(
                    self.exc_info[0], self.exc_info[1], self.exc_info[2]
                )
            )

        return error_dict


# Authentication & Authorization Errors (4xx)
class AuthenticationFailedError(BaseAPIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "authentication_failed"
    default_detail = "Authentication credentials were not provided or are invalid."


class NotAuthenticatedError(BaseAPIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_code = "not_authenticated"
    default_detail = "Authentication credentials were not provided."


class PermissionDeniedError(BaseAPIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_code = "permission_denied"
    default_detail = "You do not have permission to perform this action."


class NotFoundError(BaseAPIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_code = "not_found"
    default_detail = "The requested resource was not found."


class MethodNotAllowedError(BaseAPIException):
    status_code = status.HTTP_405_METHOD_NOT_ALLOWED
    default_code = "method_not_allowed"
    default_detail = 'Method "{method}" not allowed.'

    def __init__(self, method: str, **kwargs):
        detail = self.default_detail.format(method=method)
        super().__init__(detail=detail, **kwargs)


class ValidationError(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_code = "validation_error"
    default_detail = "Invalid input."

    def __init__(self, errors: Dict[str, Any], **kwargs):
        super().__init__(**kwargs)
        self.errors = errors

    def to_dict(self) -> Dict[str, Any]:
        return {
            "code": self.code,
            "message": str(self.detail),
            "errors": self.errors,
            **self.extra_data,
        }


# Server Errors (5xx)
class InternalServerError(BaseAPIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_code = "internal_server_error"
    default_detail = "An unexpected error occurred."


class ServiceUnavailableError(BaseAPIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_code = "service_unavailable"
    default_detail = "Service temporarily unavailable, please try again later."


# Custom Business Logic Errors
class ResourceConflictError(BaseAPIException):
    status_code = status.HTTP_409_CONFLICT
    default_code = "resource_conflict"
    default_detail = "The request conflicts with the current state of the resource."


class RateLimitExceededError(BaseAPIException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_code = "rate_limit_exceeded"
    default_detail = "Request was throttled. Expected available in {wait} seconds."

    def __init__(self, wait: int, **kwargs):
        detail = self.default_detail.format(wait=wait)
        super().__init__(detail=detail, **kwargs)


def exception_handler(exc: Exception, context: dict) -> Dict[str, Any]:
    """
    Custom exception handler for DRF that uses our custom exceptions.

    Add this to your REST_FRAMEWORK settings:

    REST_FRAMEWORK = {
        'EXCEPTION_HANDLER': 'core.exceptions.exception_handler',
        ...
    }
    """
    from django.core.exceptions import PermissionDenied
    from django.http import Http404
    from rest_framework.exceptions import APIException as DRFAPIException
    from rest_framework.views import exception_handler as drf_exception_handler
    from rest_framework_simplejwt import exceptions as jwt_exceptions

    from core.error_codes import AUTH, PERMISSION, SYSTEM, get_error_message
    from core.response import ApiResponse

    # Handle JWT token errors
    if isinstance(exc, jwt_exceptions.TokenError):
        return ApiResponse.error(
            error_code=AUTH["TOKEN_INVALID"],
            error_message=get_error_message(AUTH["TOKEN_INVALID"]),
        ).to_response(status_code=status.HTTP_401_UNAUTHORIZED)

    # Handle DRF's AuthenticationFailed and NotAuthenticated
    if (
        hasattr(exc, "get_codes")
        and hasattr(exc, "detail")
        and "token_not_valid" in str(exc.detail)
    ):
        error_code = (
            AUTH["TOKEN_EXPIRED"]
            if "expired" in str(exc.detail).lower()
            else AUTH["TOKEN_INVALID"]
        )
        return ApiResponse.error(
            error_code=error_code, error_message=get_error_message(error_code)
        ).to_response(status_code=status.HTTP_401_UNAUTHORIZED)

    # Handle DRF's IsAdminUser permission exception
    if (
        hasattr(exc, "detail")
        and hasattr(exc, "status_code")
        and exc.status_code == 403
    ):
        detail_str = str(exc.detail).lower()
        # Check for various permission error patterns
        if (
            "admin" in detail_str
            or "permission" in detail_str
            or "not allowed" in detail_str
            or "credentials" not in detail_str
        ):
            return ApiResponse.error(
                error_code=PERMISSION["INSUFFICIENT_PRIVILEGES"],
                error_message=get_error_message(PERMISSION["INSUFFICIENT_PRIVILEGES"]),
            ).to_response(status_code=status.HTTP_403_FORBIDDEN)

    # Handle custom exceptions
    if isinstance(exc, (Http404, PermissionDenied, DRFAPIException)):
        error_code = getattr(exc, "code", "error")
        error_message = str(exc.detail) if hasattr(exc, "detail") else str(exc)
        status_code = getattr(exc, "status_code", status.HTTP_400_BAD_REQUEST)

        return ApiResponse.error(
            error_code=error_code, error_message=error_message
        ).to_response(status_code=status_code)

    # Use DRF's default exception handler for other exceptions
    response = drf_exception_handler(exc, context)

    # If it's a DRF response, convert it to our format
    if response is not None:
        error_code = getattr(exc, "code", "error")
        error_message = str(exc.detail) if hasattr(exc, "detail") else str(exc)

        return ApiResponse.error(
            error_code=error_code, error_message=error_message
        ).to_response(status_code=response.status_code)

    # For unhandled exceptions, return a 500 error
    return ApiResponse.error(
        error_code=SYSTEM["INTERNAL_ERROR"],
        error_message=get_error_message(SYSTEM["INTERNAL_ERROR"]),
    ).to_response(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)
