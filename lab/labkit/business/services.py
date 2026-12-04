"""Business actions that are not pages: seeding data, checking saved rows,
and visual review."""

from __future__ import annotations

from labkit.core.api_client import ApiClient, unique_email
from labkit.core.database import Database
from labkit.core.visual import VisualCheck


class ShopApi:
    """Seed customers and orders without the UI (API first test data)."""

    def __init__(self, base_url: str):
        self.client = ApiClient(base_url)

    @staticmethod
    def new_customer() -> str:
        return unique_email()

    def place_order(self, email: str, total_cents: int) -> int:
        return self.client.create_order(email, total_cents)["id"]

    def session_for(self, user: str, ttl: int = 3600) -> dict:
        return self.client.login(user, ttl)


class OrderLedger:
    """What the shop really saved, read straight from its database."""

    def __init__(self, db_path):
        self.db = Database(db_path)

    def saved_orders(self, email: str) -> list[tuple[str, int]]:
        return self.db.rows(
            "SELECT o.status, o.total_cents FROM orders o "
            "JOIN users u ON u.id = o.user_id WHERE u.email = ? ORDER BY o.id",
            (email,),
        )


class VisualReview:
    def __init__(self, baseline_dir, snapshot_dir):
        self.check = VisualCheck(baseline_dir, snapshot_dir)

    def looks_the_same(self, page, name: str, method: str = "pixel", threshold: float = 0.1) -> bool:
        return self.check.matches(
            page.driver, name, mask_css=page.dynamic_areas, method=method, threshold=threshold
        )

    def diff_image(self, name: str):
        return self.check.diff_path(name)
