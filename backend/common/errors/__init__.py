"""Stable API error types and exception handling."""

from .codes import ErrorCode
from .exceptions import APIError

__all__ = ["APIError", "ErrorCode"]
