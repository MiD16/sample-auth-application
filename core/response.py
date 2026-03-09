"""
API response utility for consistent API responses across the application.

This module provides a standardized way to create API responses
with success, error, and exception handling.
"""

from typing import Any, Dict, Generic, Optional, Type, TypeVar, Union

from rest_framework import status
from rest_framework.response import Response

from core.exceptions import BaseAPIException

T = TypeVar("T")


class ApiResponse(Generic[T]):
    """
    A utility class for generating consistent API responses.

    Usage:
        # Success response with data
        return ApiResponse.success(data=my_data).to_response()

        # Error response using error code
        return ApiResponse.error(
            error_code="NOT_FOUND",
            error_message="The requested resource was not found"
        ).to_response(status=status.HTTP_404_NOT_FOUND)
    """

    def __init__(
        self,
        success: bool = True,
        data: Optional[Dict[str, Any]] = None,
        error_code: Optional[str] = None,
        error_message: Optional[Union[str, Dict[str, Any]]] = None,
        meta: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize API response.

        Args:
            success: Whether the operation was successful
            data: Response data (for successful responses)
            error_code: Error code (for error responses)
            error_message: Error message or validation errors (for error responses)
            meta: Additional metadata
        """
        self.success = success
        self.data = data or {}
        self.error_code = error_code
        self.error_message = error_message
        self.meta = meta or {}

    @classmethod
    def success(
        cls,
        data: Optional[Dict[str, Any]] = None,
        message: Optional[str] = None,
        meta: Optional[Dict[str, Any]] = None,
    ) -> "ApiResponse":
        """
        Create a success response.

        Args:
            data: Response data
            message: Success message
            meta: Additional metadata

        Returns:
            ApiResponse: Success response instance
        """
        response_data = data or {}

        return cls(
            success=True,
            message=message,
            data=response_data,
            meta=meta,
        )

    @classmethod
    def error(
        cls,
        error_code: str,
        error_message: Optional[Union[str, Dict[str, Any]]] = None,
        data: Optional[Dict[str, Any]] = None,
        meta: Optional[Dict[str, Any]] = None,
    ) -> "ApiResponse":
        """
        Create an error response.

        Args:
            error_code: Error code
            error_message: Error message or validation errors
            data: Additional response data
            meta: Additional metadata

        Returns:
            ApiResponse: Error response instance
        """
        return cls(
            success=False,
            data=data,
            error_code=error_code,
            error_message=error_message,
            meta=meta,
        )

    @classmethod
    def from_exception(
        cls,
        exception: Exception,
        error_code: Optional[str] = None,
        error_message: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> "ApiResponse":
        """
        Create an error response from an exception.

        Args:
            exception: The exception that occurred
            error_code: Error code (overrides exception's error code if provided)
            error_message: Error message (overrides exception's message if provided)
            data: Additional response data

        Returns:
            ApiResponse: Error response instance
        """
        if isinstance(exception, BaseAPIException):
            return cls.error(
                error_code=error_code or exception.error_code,
                error_message=error_message or exception.message,
                data=data,
            )
        else:
            return cls.error(
                error_code=error_code or "INTERNAL_ERROR",
                error_message=error_message or str(exception),
                data=data,
            )

    def to_response(self, status_code: Optional[int] = None) -> Response:
        """
        Convert to Django REST Framework Response.

        Args:
            status_code: HTTP status code (defaults based on success/error)

        Returns:
            Response: DRF Response instance
        """
        if status_code is None:
            status_code = (
                status.HTTP_200_OK if self.success else status.HTTP_400_BAD_REQUEST
            )

        response_data: Dict[str, Any] = {
            "success": self.success,
        }

        if self.success:
            response_data["data"] = self.data
        else:
            response_data["error"] = {
                "code": self.error_code,
                "message": self.error_message,
            }
            if self.data:
                response_data["data"] = self.data

        if self.meta:
            response_data["meta"] = self.meta

        return Response(response_data, status=status_code)
