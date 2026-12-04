"""Composition root: the one place where the layers are wired together.

Test files in tests/ take these fixtures as arguments and import only from
labkit.business. tests/architecture/test_layer_rules.py checks that.
"""

import pytest

from labkit.business import OrderLedger, ShopApi, VisualReview

pytest_plugins = ["labkit.infrastructure.pytest_plugin", "pytester"]


@pytest.fixture
def shop_api(base_url) -> ShopApi:
    return ShopApi(base_url)


@pytest.fixture
def ledger(db_path) -> OrderLedger:
    return OrderLedger(db_path)


@pytest.fixture
def visual_review(tmp_path) -> VisualReview:
    return VisualReview(tmp_path / "baselines", tmp_path / "snapshots")
