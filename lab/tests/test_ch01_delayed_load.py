"""Chapter 1: the load event is not "the data is on screen"."""

from labkit.business import TeamListPage


def test_team_list_shows_all_five_names(driver, base_url):
    page = TeamListPage(driver, base_url).open()
    assert page.team_names() == ["Alpha", "Bravo", "Charlie", "Delta", "Echo"]


def test_slowest_case_still_passes(driver, base_url):
    # Pin the delay to the top of the random range, so the slow path runs every time.
    page = TeamListPage(driver, base_url).open(delay=1500)
    assert len(page.team_names()) == 5
