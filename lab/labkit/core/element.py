"""BaseElement: one locator, and actions that wait for the right state.

The Chapter 17 sketch, filled in. Page objects build elements from locators,
so a locator lives in exactly one place.
"""

from __future__ import annotations

import re

from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC

from labkit.core.waits import DEFAULT_TIMEOUT, wait

# Is the centre of the element really the element, or is something on top?
# element_to_be_clickable only checks "visible and enabled" (Chapter 2).
_TOP_AT_CENTRE = """
const el = arguments[0];
const r = el.getBoundingClientRect();
const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
return top !== null && (top === el || el.contains(top));
"""


class BaseElement:
    def __init__(self, driver, locator: tuple[str, str], timeout: float = DEFAULT_TIMEOUT):
        self.driver = driver
        self.locator = locator
        self.timeout = timeout

    def find(self) -> WebElement:
        return wait(self.driver, self.timeout).until(
            EC.presence_of_element_located(self.locator),
            message=f"{self.locator} not found",
        )

    def wait_until_clickable(self) -> WebElement:
        """Visible, enabled, and not covered by anything else."""

        def ready(driver):
            element = EC.element_to_be_clickable(self.locator)(driver)
            if element and driver.execute_script(_TOP_AT_CENTRE, element):
                return element
            return False

        return wait(self.driver, self.timeout).until(
            ready, message=f"{self.locator} never became clickable and uncovered"
        )

    def click(self) -> None:
        self.wait_until_clickable().click()

    def type(self, text: str) -> None:
        element = self.wait_until_clickable()
        element.clear()
        element.send_keys(text)

    @property
    def text(self) -> str:
        return self.find().text

    def wait_for_text(self, expected: str) -> str:
        wait(self.driver, self.timeout).until(
            EC.text_to_be_present_in_element(self.locator, expected),
            message=f"{self.locator} never showed {expected!r}",
        )
        return self.text

    def wait_for_match(self, pattern: str) -> str:
        """Wait until the text matches a regular expression, and return it."""
        regex = re.compile(pattern)

        def matched(driver):
            text = driver.find_element(*self.locator).text
            return text if regex.search(text) else False

        return wait(self.driver, self.timeout).until(
            matched, message=f"{self.locator} text never matched {pattern!r}"
        )
