"""API first test data (Chapter 17): seed through HTTP, not through the UI."""

from __future__ import annotations

import uuid

import requests


def unique_email(prefix: str = "qa") -> str:
    """A fresh address per call, so parallel workers never share a customer."""
    return f"{prefix}+{uuid.uuid4().hex[:8]}@example.com"


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def create_order(self, email: str, total_cents: int) -> dict:
        response = self.session.post(
            f"{self.base_url}/api/orders",
            json={"email": email, "total_cents": total_cents},
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def orders_for(self, email: str) -> list[dict]:
        response = self.session.get(
            f"{self.base_url}/api/orders", params={"email": email}, timeout=self.timeout
        )
        response.raise_for_status()
        return response.json()["orders"]

    def login(self, user: str, ttl: int = 3600) -> dict:
        """Log in over HTTP and return the session cookie as a dict."""
        response = self.session.post(
            f"{self.base_url}/api/login", json={"user": user, "ttl": ttl}, timeout=self.timeout
        )
        response.raise_for_status()
        cookie = response.cookies.get("lab_session")
        # Match the attributes the server sets. Without sameSite, Firefox
        # treats the cookie as SameSite=None, which it rejects on plain http.
        return {"name": "lab_session", "value": cookie, "path": "/",
                "httpOnly": True, "sameSite": "Lax"}
