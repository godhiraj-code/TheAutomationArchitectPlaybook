"""Starts the app under test, or points at one that is already running."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from demo_app import start_server
from labkit.infrastructure.config import Settings


@contextmanager
def running_app(settings: Settings) -> Iterator[tuple[str, object]]:
    """Yield (base_url, server). server is None for an outside app."""
    if settings.base_url:
        yield settings.base_url.rstrip("/"), None
        return
    server = start_server()
    try:
        yield server.base_url, server
    finally:
        server.stop()
