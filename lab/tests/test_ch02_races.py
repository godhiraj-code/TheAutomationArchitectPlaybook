"""Chapter 2: the fixed versions of the five flaky demos.

Each demo in tests/flaky_demos/ has a twin here. The difference is always the
same: wait for a signal that proves the app is ready, then assert the outcome.
"""

import pytest

from labkit.business import DeleteProjectPage, SaveSettingsPage, SearchPage, SubscribePage


@pytest.mark.parametrize("delay", [None, 1200])
def test_save_waits_for_overlay_to_go(driver, base_url, delay):
    page = SaveSettingsPage(driver, base_url)
    page.open(**({"delay": delay} if delay else {}))
    assert page.save() == "Saved"


@pytest.mark.parametrize("delay", [None, 1200])
def test_subscribe_waits_for_app_ready(driver, base_url, delay):
    page = SubscribePage(driver, base_url)
    page.open(**({"delay": delay} if delay else {}))
    assert page.subscribe() == "Subscribed"


@pytest.mark.parametrize("duration", [None, 900])
def test_delete_waits_for_dialog_animation(driver, base_url, duration):
    page = DeleteProjectPage(driver, base_url)
    page.open(**({"duration": duration} if duration else {}))
    assert page.delete_project() == "Project deleted"


def test_slow_search_gets_its_results(driver, base_url):
    page = SearchPage(driver, base_url).open(delay=3500)
    assert page.search("selenium") == ["Selenium WebDriver", "Selenium Grid"]


def test_search_with_no_match_says_zero(driver, base_url):
    page = SearchPage(driver, base_url).open(delay=1500)
    assert page.search("cobol") == []
