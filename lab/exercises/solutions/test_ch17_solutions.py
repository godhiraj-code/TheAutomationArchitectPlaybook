"""Worked answers for Chapter 17."""

import subprocess
import sys
from pathlib import Path

from labkit.business import OrdersPage

ROOT = Path(__file__).resolve().parents[2]


def test_17_2_the_layer_check_catches_a_test_that_reaches_down(tmp_path):
    # Copy the rule check next to a test that imports from the core layer.
    tests = tmp_path / "tests"
    (tests / "architecture").mkdir(parents=True)
    (tests / "architecture" / "test_layer_rules.py").write_text(
        (ROOT / "tests" / "architecture" / "test_layer_rules.py").read_text()
    )
    (tests / "test_bad.py").write_text("from labkit.core.waits import wait\n")
    for layer in ("business", "core", "infrastructure"):
        (tmp_path / "labkit" / layer).mkdir(parents=True)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tests/architecture/test_layer_rules.py::test_tests_only_talk_to_the_business_layer"],
        cwd=tmp_path, capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert "tests/test_bad.py imports labkit.core.waits" in result.stdout


def test_17_3_refactored_order_history(driver, base_url, shop_api):
    """The answer to the messy starter: seed with the API, check exact ids."""
    customer = shop_api.new_customer()
    ids = [shop_api.place_order(customer, 2599) for _ in range(2)]
    assert OrdersPage(driver, base_url).open_for(customer).order_ids() == ids
