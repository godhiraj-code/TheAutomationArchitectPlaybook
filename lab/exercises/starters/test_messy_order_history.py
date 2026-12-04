"""Starter for Exercise 17.3. A messy test, the kind the book asks you to refactor.

This file is not collected by the default run (it is outside tests/).
Run it with: python -m pytest exercises/starters/test_messy_order_history.py
It usually passes. Count what is wrong with it before you read the answer.
"""

import time

from selenium.webdriver.common.by import By


def test_order_history(driver, base_url):
    email = "qa@example.com"
    # Make two orders through the UI
    for _ in range(2):
        driver.get(base_url + "/checkout.html")
        driver.find_element(By.ID, "email").send_keys(email)
        driver.find_element(By.ID, "place").click()
        time.sleep(2)
    # Check the history page
    driver.get(base_url + "/orders.html?email=" + email)
    time.sleep(2)
    rows = driver.find_elements(By.CSS_SELECTOR, "#orders tbody tr")
    assert len(rows) >= 2
