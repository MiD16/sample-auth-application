# core/pagination.py
from django.conf import settings
from rest_framework.pagination import PageNumberPagination


class DynamicPageSizePagination(PageNumberPagination):
    """
    Pagination class that allows clients to specify page size via query parameter,
    with configurable default and maximum page sizes from settings.
    """

    page_size_query_param = "page_size"

    def __init__(self):
        super().__init__()
        # Get default page size from settings with fallback to REST_FRAMEWORK setting or 20
        self.page_size = getattr(settings, "REST_FRAMEWORK", {}).get("PAGE_SIZE", 20)

        # Get max page size from settings with fallback to 100
        self.max_page_size = 100

    def get_paginated_response(self, data):
        from core.response import ApiResponse

        pagination_data = {
            'count': self.page.paginator.count,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data,
            'page_size': self.get_page_size(self.request)
        }
        
        return ApiResponse.success(data=pagination_data).to_response()