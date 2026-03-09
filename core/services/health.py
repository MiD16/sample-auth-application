from django.utils import timezone


class HealthStatusService:
    """Service for managing and providing health status information.

    This service provides methods to check and report the health status
    of the application, typically used for health check endpoints and
    monitoring purposes.
    """

    @staticmethod
    def get_status() -> dict:
        """Get the current health status of the service.

        Returns:
            dict: A dictionary containing the health status information
                including status, message, and timestamp.
        """
        return {
            "status": "healthy",
            "message": "Service is running",
            "timestamp": timezone.now().isoformat(),
        }
