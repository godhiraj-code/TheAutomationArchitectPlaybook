"""Worked answers for Chapter 4. Baselines live in tmp_path, made on the spot."""

import pytest

from labkit.business import ShopPage
from labkit.core.visual import VisualCheck


@pytest.fixture
def check(tmp_path):
    return VisualCheck(tmp_path / "baselines", tmp_path / "snapshots")


def test_4_1_zero_tolerance_finds_the_dynamic_area(driver, base_url, check):
    page = ShopPage(driver, base_url).open()
    assert check.matches(driver, "probe", method="pixel", threshold=0)  # saves the baseline
    page.open()
    # The clock shows milliseconds, so two loads never match exactly...
    assert not check.matches(driver, "probe", method="pixel", threshold=0)
    assert check.diff_path("probe").exists()  # ...and the diff image shows where


def test_4_1_masking_the_clock_makes_zero_tolerance_pass(driver, base_url, check):
    page = ShopPage(driver, base_url).open()
    assert check.matches(driver, "masked", mask_css=["#clock"], method="pixel", threshold=0)
    page.open()
    assert check.matches(driver, "masked", mask_css=["#clock"], method="pixel", threshold=0)


@pytest.mark.parametrize(
    "method, threshold, caught",
    [
        ("pixel", 0.1, True),   # Visual Guard's default threshold
        ("ssim", 5, False),     # the threshold from the book's example: the bug slips through
        ("ssim", 0.1, True),
        ("phash", 5, True),     # Hamming distance: 0 to 5 is "very close"
    ],
)
def test_4_2_which_settings_catch_the_css_bug(driver, base_url, check, method, threshold, caught):
    page = ShopPage(driver, base_url).open()
    name = f"shop_{method}"
    assert check.matches(driver, name, mask_css=["#clock"], method=method, threshold=threshold)
    page.open(bug="css")
    passed = check.matches(driver, name, mask_css=["#clock"], method=method, threshold=threshold)
    assert passed is not caught
