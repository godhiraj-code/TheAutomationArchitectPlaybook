"""Worked answers for Chapter 2."""

import pytest
from selenium.common.exceptions import ElementClickInterceptedException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from labkit.business import SaveSettingsPage


def naive_save(driver, base_url, delay):
    driver.get(f"{base_url}/overlay.html?delay={delay}")
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "save"))).click()


def test_2_3_controlled_latency_makes_the_race_fail_every_time(driver, base_url):
    # A 3 second overlay: the naive click always lands on the overlay.
    with pytest.raises(ElementClickInterceptedException):
        naive_save(driver, base_url, delay=3000)


@pytest.mark.parametrize("delay", [0, 3000])
def test_2_3_the_fix_passes_at_both_ends(driver, base_url, delay):
    assert SaveSettingsPage(driver, base_url).open(delay=delay).save() == "Saved"
