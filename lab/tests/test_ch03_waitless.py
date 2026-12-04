"""Chapter 3: what Waitless does and does not wait for.

stable_driver is a Chrome driver wrapped with waitless.stabilize() in strict
mode. The page methods used here ("_now") add no waits of their own, so any
waiting is done by Waitless. Measured with waitless 1.1.0.
"""

from labkit.business import DeleteProjectPage, SearchPage, SubscribePage


def test_waitless_waits_for_a_slow_fetch(stable_driver, base_url):
    page = SearchPage(stable_driver, base_url).open(delay=3000)
    page.start_search("selenium")
    # No explicit wait: find_elements waits until the fetch has finished.
    assert page.results_now() == ["Selenium WebDriver", "Selenium Grid"]


def test_waitless_strict_mode_waits_for_the_animation(stable_driver, base_url):
    page = DeleteProjectPage(stable_driver, base_url).open(duration=900)
    page.open_dialog()
    page.confirm_now()
    assert page.result_now() == "Project deleted"


def test_a_quiet_page_is_not_proof_that_the_app_is_ready(stable_driver, base_url):
    """Documents a limit. The click handler arrives in a script that loads
    3 seconds later. A script download is not a fetch or XHR request, so
    Waitless sees a quiet page and lets the click through too early.
    The fix is the app's ready signal (see SubscribePage.subscribe)."""
    page = SubscribePage(stable_driver, base_url).open(delay=3000)
    page.click_subscribe_now()
    page.wait_until_ready()  # the handler is attached now
    assert page.result_now() == ""  # but the early click was lost for good
