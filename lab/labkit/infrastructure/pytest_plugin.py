"""pytest wiring: settings, the app under test, browsers and failure evidence.

Loaded from tests/conftest.py with pytest_plugins. Every xdist worker is its
own process, so each worker starts its own demo app and SQLite file.
"""

from __future__ import annotations

import pytest
from waitless import StabilizationConfig, stabilize

from labkit.infrastructure.app_server import running_app
from labkit.infrastructure.artifacts import save_failure_evidence
from labkit.infrastructure.config import Settings
from labkit.infrastructure.driver_factory import DriverFactory


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Keep each phase's report on the test item, so fixtures can see
    # whether the test failed (the "Screenshot on Failure" tool, Chapter 2).
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings.from_env()


@pytest.fixture(scope="session")
def demo_app(settings):
    with running_app(settings) as (base_url, server):
        yield {"base_url": base_url, "server": server}


@pytest.fixture(scope="session")
def base_url(demo_app) -> str:
    return demo_app["base_url"]


@pytest.fixture(scope="session")
def db_path(demo_app):
    server = demo_app["server"]
    if server is None:
        pytest.skip("database checks need the app that the suite starts itself")
    return server.db_path


def _quit_with_evidence(drv, request, settings):
    try:
        rep_call = getattr(request.node, "rep_call", None)
        if rep_call is not None and rep_call.failed:
            saved = save_failure_evidence(drv, request.node.nodeid, settings.artifacts_dir)
            for path in saved:
                print(f"evidence: {path}")
    finally:
        drv.quit()


@pytest.fixture
def driver(settings, request):
    drv = DriverFactory(settings).create()
    yield drv
    _quit_with_evidence(drv, request, settings)


@pytest.fixture
def stable_driver(settings, request):
    """A driver wrapped by Waitless (Chapter 3). Strict mode also waits for
    animations and layout. A quiet page is still not proof of a correct page."""
    raw = DriverFactory(settings).create()
    drv = stabilize(raw, config=StabilizationConfig.strict())
    yield drv
    _quit_with_evidence(raw, request, settings)
