"""Worked answer for Chapter 9: host, root, target, and a fast failure."""

import time

import pytest
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By


def test_9_1_host_root_target_and_a_missing_target(driver, base_url):
    driver.get(base_url + "/shadow.html")
    host = driver.find_element(By.ID, "card")                 # host 1: <profile-card>
    inner_host = host.shadow_root.find_element(By.CSS_SELECTOR, "name-badge")  # host 2
    root = inner_host.shadow_root                              # the root that holds the target
    assert root.find_element(By.CSS_SELECTOR, ".name").text == "Ada Lovelace"

    # A target that is not there fails at once, not after a long timeout.
    start = time.perf_counter()
    with pytest.raises(NoSuchElementException):
        root.find_element(By.CSS_SELECTOR, ".unfollow")
    assert time.perf_counter() - start < 2

    # document level CSS does not reach into a shadow root
    assert driver.find_elements(By.CSS_SELECTOR, ".follow") == []
