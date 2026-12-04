"""The naive "before" versions. Compare each one with its fixed twin.

    before (this file)                  after
    test_list_read_right_after_load     tests/test_ch01_delayed_load.py
    test_list_read_after_fixed_sleep    tests/test_ch01_delayed_load.py
    test_clickable_is_not_uncovered     tests/test_ch02_races.py::test_save_waits_for_overlay_to_go
    test_click_before_handler_attached  tests/test_ch02_races.py::test_subscribe_waits_for_app_ready
    test_click_during_animation         tests/test_ch02_races.py::test_delete_waits_for_dialog_animation
    test_timeout_too_short_for_search   tests/test_ch02_races.py::test_slow_search_gets_its_results

Each page picks a random delay when the URL has no ?delay=, so most of these
fail only some of the time, the way real flaky tests do.
"""

import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def test_list_read_right_after_load(driver, base_url):
    # driver.get returns after the load event. The list comes later.
    driver.get(base_url + "/delayed.html")
    assert len(driver.find_elements(By.CSS_SELECTOR, "#items li")) == 5


def test_list_read_after_fixed_sleep(driver, base_url):
    # The delay is random between 0.2 and 1.5 seconds. 0.8 is "usually enough".
    driver.get(base_url + "/delayed.html")
    time.sleep(0.8)
    assert len(driver.find_elements(By.CSS_SELECTOR, "#items li")) == 5


def test_clickable_is_not_uncovered(driver, base_url):
    # element_to_be_clickable means visible and enabled. The overlay on top
    # does not change either, so the click can still be intercepted.
    driver.get(base_url + "/overlay.html")
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "save"))).click()
    assert driver.find_element(By.ID, "result").text == "Saved"


def test_click_before_handler_attached(driver, base_url):
    # The click succeeds as far as Selenium knows, but no handler is there yet,
    # so nothing happens. A long outcome wait cannot bring the click back.
    driver.get(base_url + "/race.html")
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "subscribe"))).click()
    WebDriverWait(driver, 3).until(
        EC.text_to_be_present_in_element((By.ID, "result"), "Subscribed")
    )


def test_click_during_animation(driver, base_url):
    # The dialog takes 0.2 to 0.9 seconds to slide in and ignores clicks
    # until it stops. 0.5 seconds of sleep is a guess.
    driver.get(base_url + "/modal.html")
    driver.find_element(By.ID, "open").click()
    time.sleep(0.5)
    driver.find_element(By.ID, "confirm").click()
    assert driver.find_element(By.ID, "result").text == "Project deleted"


def test_timeout_too_short_for_search(driver, base_url):
    # The search takes 1.5 to 3.5 seconds. A 2 second wait passes on a fast day.
    driver.get(base_url + "/search.html")
    driver.find_element(By.ID, "q").send_keys("selenium")
    driver.find_element(By.ID, "go").click()
    WebDriverWait(driver, 2).until(EC.text_to_be_present_in_element((By.ID, "status"), "results"))
