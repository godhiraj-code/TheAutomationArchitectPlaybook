"""Chapter 9: host, root, target. Two open shadow roots, native Selenium API."""

from labkit.business import ProfileCardPage


def test_follow_button_inside_nested_shadow_roots(driver, base_url):
    page = ProfileCardPage(driver, base_url).open()
    assert page.name() == "Ada Lovelace"
    assert page.follow() == "Following"
