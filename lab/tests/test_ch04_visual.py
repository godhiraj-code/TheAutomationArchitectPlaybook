"""Chapter 4: mask what changes on its own, and catch a real CSS change.

Baselines are made inside the test (tmp_path) on the same machine, so the
test does not depend on the fonts of whoever made a committed baseline.
"""

from labkit.business import ShopPage


def test_same_page_matches_when_the_clock_is_masked(driver, base_url, visual_review):
    page = ShopPage(driver, base_url).open()
    assert visual_review.looks_the_same(page, "shop")  # first run saves the baseline
    page.open()
    assert visual_review.looks_the_same(page, "shop")


def test_css_bug_is_caught(driver, base_url, visual_review):
    page = ShopPage(driver, base_url).open()
    assert visual_review.looks_the_same(page, "shop")
    page.open(bug="css")
    assert not visual_review.looks_the_same(page, "shop")
    assert visual_review.diff_image("shop").exists()
