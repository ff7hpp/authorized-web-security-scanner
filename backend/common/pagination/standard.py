"""Versioned page-number pagination for collection endpoints."""

from __future__ import annotations

from math import ceil
from urllib.parse import urlsplit, urlunsplit

from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from common.api.responses import paginated_response


class StandardPagination(PageNumberPagination):
    """Use documented page parameters and a stable collection envelope."""

    page_size = 20
    page_size_query_param = "page_size"
    page_query_param = "page"
    max_page_size = 100

    @staticmethod
    def _relative_link(link: str | None) -> str | None:
        if not link:
            return None
        parsed = urlsplit(link)
        return urlunsplit(("", "", parsed.path, parsed.query, ""))

    def get_paginated_response(self, data: object) -> Response:
        page = self.page
        if page is None:
            raise RuntimeError("Pagination response requested before pagination was initialized")
        page_size = page.paginator.per_page
        total_items = page.paginator.count
        total_pages = ceil(total_items / page_size) if page_size else 0
        return paginated_response(
            data,
            {
                "page": page.number,
                "page_size": page_size,
                "total_items": total_items,
                "total_pages": total_pages,
                "next": self._relative_link(self.get_next_link()),
                "previous": self._relative_link(self.get_previous_link()),
            },
        )
