"""Worked answer for Chapter 10: Lumos against the native API on shadow.html."""

import time

import lumos  # noqa: F401  (adds find_shadow to WebDriver)
import pytest
from lumos import ElementNotFoundError
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

PATH = "profile-card > name-badge > button.follow"


def native_follow_button(driver):
    card = driver.find_element(By.ID, "card")
    badge = card.shadow_root.find_element(By.CSS_SELECTOR, "name-badge")
    return badge.shadow_root.find_element(By.CSS_SELECTOR, "button.follow")


def test_10_1_native_and_lumos_find_the_same_button(driver, base_url):
    driver.get(base_url + "/shadow.html")
    assert native_follow_button(driver) == driver.find_shadow(PATH)


def test_10_1_missing_target_fails_within_the_timeout(driver, base_url):
    driver.get(base_url + "/shadow.html")
    start = time.monotonic()
    with pytest.raises(ElementNotFoundError):
        driver.find_shadow("profile-card > name-badge > button.unfollow", timeout=2)
    assert time.monotonic() - start < 5


def test_10_1_late_component_native_fails_at_once_lumos_waits(driver, base_url):
    driver.get(base_url + "/shadow.html?delay=1500")
    with pytest.raises(NoSuchElementException):
        native_follow_button(driver)  # the inner badge is not there yet
    button = driver.find_shadow(PATH, timeout=10)
    assert button.text == "Follow"
