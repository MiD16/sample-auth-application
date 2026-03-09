from rest_framework.permissions import BasePermission


class HealthStatusPermission(BasePermission):
    """
    Permission class that always returns True for health check endpoints.
    Allows access to health endpoints regardless of authentication status.
    """

    def has_permission(self, request, view):
        return True

    def has_object_permission(self, request, view, obj):
        return True
