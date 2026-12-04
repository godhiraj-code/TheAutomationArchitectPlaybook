"""Worked answers for Chapter 1. Run: python -m pytest exercises/solutions/test_ch01_solutions.py"""

from labkit.business import TeamListPage


def test_1_1_load_event_is_not_the_data(driver, base_url):
    # Pin the delay so the result is the same every run.
    driver.get(base_url + "/delayed.html?delay=1500")
    state = driver.execute_script(
        "return [document.readyState, document.querySelectorAll('#items li').length,"
        " document.getElementById('status').textContent];"
    )
    # The load event has fired, but the list has not arrived yet.
    assert state == ["complete", 0, "Loading..."]


def test_1_2_wait_for_the_outcome_instead(driver, base_url):
    page = TeamListPage(driver, base_url).open(delay=1500)
    assert page.team_names() == ["Alpha", "Bravo", "Charlie", "Delta", "Echo"]
