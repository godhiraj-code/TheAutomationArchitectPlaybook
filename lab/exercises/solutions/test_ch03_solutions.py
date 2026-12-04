"""Worked answers for Chapter 3. Measured with waitless 1.1.0 and Chrome.

Exercise 3.1 asks which demo pages Waitless alone makes pass. Each test
below pins the delay, so the answer is the same on every run.
"""

import pytest
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    ElementNotInteractableException,
)
from selenium.webdriver.common.by import By
from waitless import StabilizationConfig, StabilizationTimeout, get_diagnostics, stabilize


@pytest.fixture
def raw_driver(settings):
    from labkit.infrastructure.driver_factory import DriverFactory

    drv = DriverFactory(settings).create()
    yield drv
    drv.quit()


def test_3_1_slow_fetch_after_a_click_is_handled(raw_driver, base_url):
    d = stabilize(raw_driver)
    d.get(base_url + "/search.html?delay=3000")
    d.find_element(By.ID, "q").send_keys("selenium")
    d.find_element(By.ID, "go").click()
    assert len(d.find_elements(By.CSS_SELECTOR, "#results .result")) == 2


def test_3_1_fetch_started_by_the_load_event_is_missed(raw_driver, base_url):
    # Waitless injects its tracker with execute_script after the page has
    # loaded. This fetch starts in the load handler, before that, so it is
    # never counted and the page looks quiet too early.
    d = stabilize(raw_driver)
    d.get(base_url + "/delayed.html?delay=1500")
    assert len(d.find_elements(By.CSS_SELECTOR, "#items li")) == 0


def test_3_1_animation_needs_strict_mode(raw_driver, base_url):
    d = stabilize(raw_driver)  # normal mode: animations do not block
    d.get(base_url + "/modal.html?duration=900")
    d.find_element(By.ID, "open").click()
    with pytest.raises((ElementNotInteractableException, ElementClickInterceptedException)):
        d.find_element(By.ID, "confirm").click()


def test_3_1_strict_mode_waits_for_the_animation(raw_driver, base_url):
    d = stabilize(raw_driver, config=StabilizationConfig.strict())
    d.get(base_url + "/modal.html?duration=900")
    d.find_element(By.ID, "open").click()
    d.find_element(By.ID, "confirm").click()
    assert d.find_element(By.ID, "result").text == "Project deleted"


def test_3_1_overlay_timer_is_invisible_to_waitless(raw_driver, base_url):
    # The overlay waits on a JavaScript timer. A timer is not a DOM change,
    # a request or a running animation, so nothing tells Waitless to wait.
    d = stabilize(raw_driver, config=StabilizationConfig.strict())
    d.get(base_url + "/overlay.html?delay=2000")
    with pytest.raises(ElementClickInterceptedException):
        d.find_element(By.ID, "save").click()


def test_3_2_diagnostics_name_the_busy_signal(raw_driver, base_url):
    d = stabilize(raw_driver, config=StabilizationConfig(timeout=1))
    d.get(base_url + "/search.html?delay=5000")
    d.find_element(By.ID, "q").send_keys("pytest")
    d.find_element(By.ID, "go").click()
    with pytest.raises(StabilizationTimeout):
        d.find_element(By.ID, "status")
    diagnostics = get_diagnostics(d)
    assert "pending_requests" in diagnostics["blocking_factors"]
