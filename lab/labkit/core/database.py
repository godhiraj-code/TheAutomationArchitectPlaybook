"""A tiny read helper for checking what the app saved (Chapter 20)."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class Database:
    def __init__(self, path: Path):
        self.path = path

    def rows(self, sql: str, params: tuple = ()) -> list[tuple]:
        with sqlite3.connect(self.path) as conn:
            return conn.execute(sql, params).fetchall()

    def plan(self, sql: str, params: tuple = ()) -> list[str]:
        """The detail column of EXPLAIN QUERY PLAN, one string per step."""
        return [row[3] for row in self.rows("EXPLAIN QUERY PLAN " + sql, params)]
