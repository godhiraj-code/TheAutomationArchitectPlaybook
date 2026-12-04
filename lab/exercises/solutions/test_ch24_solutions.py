"""Worked answers for Chapter 24: the hub, a read-only observer, and one
allowlisted intervention, on the lab's alert page."""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .constellation import AlertHandler, FakeClock, Hub, observe_alert

KNOWN = "Session will expire soon"


def open_status(driver, base_url, query=""):
    driver.get(base_url + "/alert.html" + query)
    WebDriverWait(driver, 10).until(EC.alert_is_present())
    return observe_alert(driver)


def test_24_1_read_only_observer_changes_nothing(driver, base_url):
    event = open_status(driver, base_url)
    handler = AlertHandler(Hub(FakeClock()), driver, [KNOWN], read_only=True)
    assert handler.handle(event, "action-030", deadline=10) == "proposed only (read-only mode)"
    assert observe_alert(driver) == {"kind": "alert", "text": KNOWN}  # still open
    driver.switch_to.alert.dismiss()  # clean up as the test, not as a service


def test_24_1_one_allowed_intervention_then_check_the_outcome(driver, base_url):
    event = open_status(driver, base_url)
    handler = AlertHandler(Hub(FakeClock()), driver, [KNOWN], read_only=False)
    assert handler.handle(event, "action-031", deadline=10) == "accepted"
    assert observe_alert(driver) is None
    assert driver.find_element(By.ID, "msg").text == "Ready"  # the page itself, checked separately


def test_24_2_unknown_alert_is_kept_and_recorded(driver, base_url):
    event = open_status(driver, base_url, "?text=Payment+failed")
    handler = AlertHandler(Hub(FakeClock()), driver, [KNOWN], read_only=False)
    assert handler.handle(event, "action-032", deadline=10) == "rejected: not on the allowlist"
    assert observe_alert(driver)["text"] == "Payment failed"  # left for the test to fail on
    assert handler.history[-1]["event"]["text"] == "Payment failed"
    driver.switch_to.alert.dismiss()


def test_24_2_duplicate_and_late_events_cause_no_second_action(driver, base_url):
    event = open_status(driver, base_url)
    clock = FakeClock()
    handler = AlertHandler(Hub(clock), driver, [KNOWN], read_only=False)
    assert handler.handle(event, "action-033", deadline=10) == "accepted"
    # The same event is delivered again. No alert is open, so a second
    # dismiss would raise; the hub stops it before it gets that far.
    assert handler.handle(event, "action-033", deadline=10) == "rejected: duplicate"
    clock.now = 12.0
    assert handler.handle(event, "action-034", deadline=10) == "rejected: stale"
