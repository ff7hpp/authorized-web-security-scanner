"""Small transaction helpers for critical multi-write operations."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager

from django.db import transaction


@contextmanager
def atomic() -> Iterator[None]:
    """Run a critical operation inside Django's atomic transaction boundary."""

    with transaction.atomic():
        yield


def on_commit[T](callback: Callable[[], T]) -> None:
    """Schedule a side effect only after the surrounding transaction commits."""

    transaction.on_commit(callback)
