"""Waits for outcomes, not for time (Chapters 1 and 2)."""

from __future__ import annotations

from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# A generous ceiling. WebDriverWait returns as soon as the condition is true,
# so a long timeout costs nothing when the app is fast (Chapter 2, Category 2).
DEFAULT_TIMEOUT = 15

ANIMATIONS_SCRIPT = """
const done = arguments[arguments.length - 1];
const deadline = performance.now() + arguments[0] * 1000;
const check = () => {
    const running = document.getAnimations().filter(a =>
        a.playState === 'running' &&
        // Skip infinite animations such as spinners: they never finish
        a.effect.getComputedTiming().endTime !== Infinity
    );
    if (running.length === 0) {
        done(null);
    } else if (performance.now() > deadline) {
        done(running.length + ' animation(s) still running');
    } else {
        requestAnimationFrame(check);
    }
};
check();
"""


def wait(driver, timeout: float = DEFAULT_TIMEOUT) -> WebDriverWait:
    return WebDriverWait(driver, timeout)


def wait_for_text(driver, locator, text: str, timeout: float = DEFAULT_TIMEOUT) -> None:
    wait(driver, timeout).until(
        EC.text_to_be_present_in_element(locator, text),
        message=f"text {text!r} did not appear in {locator}",
    )


def wait_for_gone(driver, locator, timeout: float = DEFAULT_TIMEOUT) -> None:
    wait(driver, timeout).until(
        EC.invisibility_of_element_located(locator),
        message=f"{locator} is still visible",
    )


def wait_for_js(driver, expression: str, timeout: float = DEFAULT_TIMEOUT) -> None:
    """Wait until a JavaScript expression is true, such as an app ready flag."""
    wait(driver, timeout).until(
        lambda d: d.execute_script(f"return Boolean({expression});"),
        message=f"JavaScript condition never became true: {expression}",
    )


def wait_for_animations(driver, timeout: float = 5) -> None:
    """Wait until finite CSS and Web Animations have finished.

    Same idea as the Chapter 2 helper. It uses execute_async_script, so the
    script timeout must be longer than the wait itself.
    """
    driver.set_script_timeout(timeout + 5)
    error = driver.execute_async_script(ANIMATIONS_SCRIPT, timeout)
    if error:
        raise TimeoutError(error)
