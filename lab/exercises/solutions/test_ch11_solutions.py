"""Worked answers for Chapter 11. No Selector Scout code: it is not published.
These checks work on any suggested locator, from a person or a tool."""

import pytest
from selenium.webdriver.common.by import By

# Suggestions for "the Team plan's Buy button", from most to least brittle.
CANDIDATES = {
    "position": (By.CSS_SELECTOR, "#plans .card:nth-child(2) button"),
    "text": (By.XPATH, "//button[text()='Buy now']"),
    "class": (By.CSS_SELECTOR, "button.buy"),
    "test id": (By.CSS_SELECTOR, "[data-testid='buy-team']"),
    "meaning": (By.XPATH, "//div[@data-plan='team']//button[normalize-space()='Buy now']"),
}


def matches(driver, locator):
    return driver.find_elements(*locator)


def plan_of(element):
    return element.find_element(By.XPATH, "./ancestor::div[@data-plan]").get_attribute("data-plan")


def test_11_1_reject_ambiguous_suggestions(driver, base_url):
    driver.get(base_url + "/plans.html")
    counts = {name: len(matches(driver, loc)) for name, loc in CANDIDATES.items()}
    assert counts == {"position": 1, "text": 2, "class": 2, "test id": 1, "meaning": 1}


@pytest.mark.parametrize("name", ["test id", "meaning"])
def test_11_2_good_locators_keep_their_business_identity(driver, base_url, name):
    for query in ("", "?order=reversed"):
        driver.get(base_url + "/plans.html" + query)
        (element,) = matches(driver, CANDIDATES[name])
        assert plan_of(element) == "team"


def test_11_2_position_locator_silently_picks_the_wrong_plan(driver, base_url):
    driver.get(base_url + "/plans.html?order=reversed")
    (element,) = matches(driver, CANDIDATES["position"])
    assert plan_of(element) == "starter"  # still exactly one match, but the wrong one
