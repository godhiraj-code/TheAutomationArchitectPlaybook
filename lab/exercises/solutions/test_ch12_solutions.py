"""Worked answer for Chapter 12, Exercise 12.2: why "the text stopped
changing" is a guess, and the page's own completion signal is not."""

import time

from selenium.webdriver.common.by import By

from labkit.business import ChatPage


def wait_for_quiet_text(driver, quiet=0.3, timeout=10):
    """Return the reply once it is not empty and has not changed for `quiet` s."""
    deadline = time.monotonic() + timeout
    last, last_change = None, time.monotonic()
    while time.monotonic() < deadline:
        text = driver.find_element(By.ID, "reply").text
        if text != last:
            last, last_change = text, time.monotonic()
        elif text and time.monotonic() - last_change >= quiet:
            return text
        time.sleep(0.05)
    raise TimeoutError("text never went quiet")


def test_12_2_quiet_text_returns_early_when_words_are_slow(driver, base_url):
    page = ChatPage(driver, base_url).open(chunk_ms=1000)
    page.ask()
    early = wait_for_quiet_text(driver, quiet=0.3)
    assert early != "The capital of France is Paris."  # a partial answer
    assert page.wait_until_finished() == "done"
    assert page.reply() == "The capital of France is Paris."
