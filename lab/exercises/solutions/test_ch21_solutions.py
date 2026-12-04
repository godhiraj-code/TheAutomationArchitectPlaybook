"""Worked answers for Chapter 21."""

import logging

import pytest
from selenium.common.exceptions import StaleElementReferenceException

from labkit.business import StatusPage
from labkit.core.recovery import with_recovery


class AlwaysStale:
    driver = None

    @with_recovery(max_attempts=2, delay=0)
    def message(self):
        raise StaleElementReferenceException("element is gone")


def test_21_1_the_original_error_comes_out_when_recovery_fails(caplog):
    with caplog.at_level(logging.WARNING, logger="recovery"):
        with pytest.raises(StaleElementReferenceException, match="element is gone"):
            AlwaysStale().message()
    assert caplog.text.count("stale element") == 1  # one recovery, then the real error


def recoveries(caplog):
    return [r for r in caplog.records if r.name == "recovery"]


def test_21_2_a_recovery_budget_makes_recoveries_visible(driver, base_url, caplog):
    page = StatusPage(driver, base_url).open()
    page.wait_for_session_warning()
    with caplog.at_level(logging.WARNING, logger="recovery"):
        assert page.message() == "Ready"
        assert page.message() == "Ready"  # second call: nothing left to recover from
    # Budget: one known interruption per page visit. More than that is a bug report.
    assert len(recoveries(caplog)) == 1
