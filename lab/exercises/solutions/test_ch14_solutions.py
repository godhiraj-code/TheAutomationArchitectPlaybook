"""Worked answer for Chapter 14: the same flow at two screen scales.

Visual Sonar runs on Windows remote desktops, which the lab does not have.
The idea it depends on can be checked in Chrome: an image based tool sees
screen pixels, and screen pixels move when the scale changes, even though
the page layout (CSS pixels) does not.
"""

import dataclasses
from io import BytesIO

import pytest
from PIL import Image

from labkit.infrastructure.artifacts import save_failure_evidence
from labkit.infrastructure.driver_factory import DriverFactory


@pytest.fixture
def scaled_driver(settings, request):
    if settings.browser != "chrome":
        pytest.skip("--force-device-scale-factor is a Chrome flag")
    drivers = []

    def make(scale):
        extra = settings.chrome_args + [f"--force-device-scale-factor={scale}"]
        drv = DriverFactory(dataclasses.replace(settings, chrome_args=extra)).create()
        drivers.append(drv)
        return drv

    yield make
    for drv in drivers:
        drv.quit()


def measure(driver, base_url):
    driver.get(base_url + "/visual.html")
    css = driver.find_element("id", "buy").rect
    ratio = driver.execute_script("return window.devicePixelRatio")
    inner = driver.execute_script("return window.innerWidth")
    shot = Image.open(BytesIO(driver.get_screenshot_as_png()))
    return {"css_x": css["x"], "ratio": ratio, "inner": inner, "shot_width": shot.width,
            "pixel_x": round(css["x"] * ratio)}


def test_14_1_screen_pixels_move_when_the_scale_changes(scaled_driver, base_url, tmp_path):
    one = measure(scaled_driver(1), base_url)
    big_driver = scaled_driver(1.5)
    big = measure(big_driver, base_url)
    print(one, big)
    assert abs(one["css_x"] - big["css_x"]) < 1  # the layout is the same (to the pixel)
    assert (one["ratio"], big["ratio"]) == (1, 1.5)
    assert big["shot_width"] == round(big["inner"] * 1.5)
    assert big["pixel_x"] != one["pixel_x"]      # a recorded screen position is now wrong
    # Scaling the saved position by the ratio, as Visual Sonar does, finds it again.
    assert abs(one["pixel_x"] * 1.5 - big["pixel_x"]) <= 1
    # Keep evidence for both scales, as the chapter asks.
    assert save_failure_evidence(big_driver, "scale_1_5", tmp_path)
