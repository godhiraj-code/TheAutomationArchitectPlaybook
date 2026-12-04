"""A written flaky test policy, enforced in code (Chapter 18).

    @pytest.mark.quarantine(owner="dhiraj", until="2027-01-31", reason="race in search")

Rules
1. A quarantined test needs an owner, a deadline (YYYY-MM-DD) and a reason.
   A marker without them fails the test, so nobody can quarantine silently.
2. By default quarantined tests are skipped, and the skip reason names the
   owner and the deadline, so the report shows the debt.
3. --run-quarantined runs them, for the nightly job that collects evidence.
4. After the deadline the test fails instead of skipping. Fix it, delete it,
   or renew the deadline in a reviewed change.
"""

from __future__ import annotations

from datetime import date

import pytest

REQUIRED = ("owner", "until", "reason")
_ERROR = pytest.StashKey[str]()


def pytest_addoption(parser):
    parser.addoption(
        "--run-quarantined",
        action="store_true",
        default=False,
        help="run tests marked quarantine instead of skipping them",
    )


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "quarantine(owner, until, reason): known flaky test under the flaky test policy",
    )


def _check(marker, today: date) -> tuple[str, str]:
    """Return ("fail" | "skip" | "run", message)."""
    missing = [key for key in REQUIRED if not marker.kwargs.get(key)]
    if missing:
        return "fail", f"quarantine marker is missing: {', '.join(missing)}"
    try:
        deadline = date.fromisoformat(str(marker.kwargs["until"]))
    except ValueError:
        return "fail", f"quarantine 'until' must be YYYY-MM-DD, got {marker.kwargs['until']!r}"
    owner, reason = marker.kwargs["owner"], marker.kwargs["reason"]
    if deadline < today:
        return "fail", f"quarantine expired on {deadline} (owner {owner}): fix, delete or renew"
    return "skip", f"quarantined until {deadline}, owner {owner}: {reason}"


def pytest_collection_modifyitems(config, items):
    run_them = config.getoption("--run-quarantined")
    today = date.today()
    for item in items:
        marker = item.get_closest_marker("quarantine")
        if marker is None:
            continue
        action, message = _check(marker, today)
        if action == "fail":
            item.stash[_ERROR] = message
        elif not run_them:
            item.add_marker(pytest.mark.skip(reason=message))


def pytest_runtest_setup(item):
    message = item.stash.get(_ERROR, None)
    if message:
        pytest.fail(message, pytrace=False)
