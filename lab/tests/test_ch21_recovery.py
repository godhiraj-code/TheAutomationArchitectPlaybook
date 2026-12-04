"""Chapter 21: a recovery handles a named interruption and logs it."""

import logging

from labkit.business import StatusPage


def test_alert_is_dismissed_and_logged(driver, base_url, caplog):
    page = StatusPage(driver, base_url).open()
    page.wait_for_session_warning()
    with caplog.at_level(logging.WARNING, logger="recovery"):
        assert page.message() == "Ready"
    assert "unexpected alert" in caplog.text
