"""Recovery scenarios from Chapter 21: handle only named interruptions,
log every recovery, and re-raise the original error when attempts run out."""

from __future__ import annotations

import logging
import time
from functools import wraps

from selenium.common.exceptions import (
    NoAlertPresentException,
    StaleElementReferenceException,
    UnexpectedAlertPresentException,
)

log = logging.getLogger("recovery")


def with_recovery(max_attempts: int = 3, delay: float = 0.5):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(self, *args, **kwargs)
                except UnexpectedAlertPresentException as error:
                    if attempt == max_attempts:
                        raise
                    log.warning(
                        "%s attempt %d: unexpected alert %r, dismissing it",
                        func.__name__, attempt, error.alert_text,
                    )
                    try:
                        self.driver.switch_to.alert.dismiss()
                    except NoAlertPresentException:
                        pass  # the browser already closed it
                except StaleElementReferenceException:
                    if attempt == max_attempts:
                        raise
                    log.warning("%s attempt %d: stale element, finding it again",
                                func.__name__, attempt)
                    time.sleep(delay)

        return wrapper

    return decorator
