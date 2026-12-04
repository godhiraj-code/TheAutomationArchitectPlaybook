"""Save and restore cookies and localStorage with plain Selenium (Chapter 6).

Cookies can only be added to a page on their own domain, so restore() opens
a page on the origin first.
"""

from __future__ import annotations

import json
from pathlib import Path


def save_state(driver, path: Path) -> None:
    state = {
        "cookies": driver.get_cookies(),
        "local_storage": driver.execute_script(
            "return Object.fromEntries(Object.entries(localStorage));"
        ),
    }
    path.write_text(json.dumps(state, indent=2), encoding="utf-8")


def restore_state(driver, path: Path, origin: str) -> None:
    state = json.loads(path.read_text(encoding="utf-8"))
    driver.get(origin + "/index.html")  # a page on the cookie's domain
    for cookie in state["cookies"]:
        driver.add_cookie(cookie)
    for key, value in state["local_storage"].items():
        driver.execute_script("localStorage.setItem(arguments[0], arguments[1]);", key, value)


def add_cookie(driver, origin: str, cookie: dict) -> None:
    driver.get(origin + "/index.html")
    driver.add_cookie(cookie)
