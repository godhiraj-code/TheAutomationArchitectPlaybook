"""Worked answers for Chapter 20, against the demo app's own SQLite file."""

from labkit.core.database import Database


def test_20_2_function_on_the_column_scans_but_a_range_searches(db_path):
    db = Database(db_path)
    by_function = db.plan("SELECT id FROM orders WHERE strftime('%Y', created_at) = '2026'")
    by_range = db.plan(
        "SELECT id FROM orders WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'"
    )
    assert by_function[0].startswith("SCAN")
    assert by_range[0].startswith("SEARCH")


def test_20_2_the_ledger_query_plan(db_path):
    # The query OrderLedger.saved_orders uses. Read the plan, do not guess it.
    db = Database(db_path)
    plan = db.plan(
        "SELECT o.status, o.total_cents FROM orders o "
        "JOIN users u ON u.id = o.user_id WHERE u.email = ? ORDER BY o.id",
        ("qa@example.com",),
    )
    print("\n".join(plan))
    # users.email is UNIQUE, so SQLite has an index for it and can SEARCH users.
    assert any(step.startswith("SEARCH u USING") for step in plan)
    # orders has no index on user_id, so it is read in full.
    assert any(step.startswith("SCAN o") for step in plan)
