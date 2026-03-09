"""
JWT (JSON Web Token) utility functions.

This module contains utilities for handling JWT operations,
permissions extraction, and token management.
"""

from typing import Set

from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import UntypedToken


class JWTPermissionMixin:
    """
    Mixin for extracting permissions from JWT tokens.
    """

    def get_permissions_from_token(self, request) -> Set[str]:
        """
        Extract permissions from JWT token in request.
        Returns a set of permission strings.

        Args:
            request: Django HTTP request object

        Returns:
            set: Set of permission strings or empty set if invalid
        """
        # Get JWT token from Authorization header
        auth_header = request.META.get("HTTP_AUTHORIZATION", "").split()
        if (
            not auth_header
            or len(auth_header) != 2
            or auth_header[0].lower() != "bearer"
        ):
            return set()

        try:
            # Decode token without verification (we trust the authentication)
            token = UntypedToken(auth_header[1])
            permissions = token.get("permissions", [])
            
            # Ensure permissions is a list and contains only strings
            if not isinstance(permissions, list):
                # If permissions is not a list, try to convert it or return empty set
                if isinstance(permissions, str):
                    # If it's a string, split by comma or return as single permission
                    permissions = [perm.strip() for perm in permissions.split(",") if perm.strip()]
                else:
                    # If it's neither list nor string, return empty set
                    return set()
            
            # Filter out non-string permissions and strip whitespace
            valid_permissions = set()
            for perm in permissions:
                if isinstance(perm, str):
                    valid_permissions.add(perm.strip())
            
            return valid_permissions
            
        except (InvalidToken, TokenError, Exception) as e:
            # Log the error for debugging purposes
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error extracting permissions from JWT token: {e}")
            return set()
