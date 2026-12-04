"""Failure evidence: a screenshot, the page HTML and the browser version."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path


def _safe(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", name)[:150]


def save_failure_evidence(driver, test_name: str, folder: Path) -> list[Path]:
    folder.mkdir(parents=True, exist_ok=True)
    try:
        # An open alert blocks screenshots. Record its text, then close it.
        alert = driver.switch_to.alert
        (folder / f"{_safe(test_name)}_alert.txt").write_text(alert.text, encoding="utf-8")
        alert.dismiss()
    except Exception:  # noqa: BLE001 (no alert is the normal case)
        pass
    stem = f"{_safe(test_name)}_{datetime.now():%Y%m%d_%H%M%S}"
    saved = []
    png = folder / f"{stem}.png"
    if driver.save_screenshot(str(png)):
        saved.append(png)
    html = folder / f"{stem}.html"
    html.write_text(driver.page_source, encoding="utf-8")
    saved.append(html)
    info = folder / f"{stem}.txt"
    caps = driver.capabilities
    info.write_text(
        f"url={driver.current_url}\n"
        f"browser={caps.get('browserName')} {caps.get('browserVersion')}\n",
        encoding="utf-8",
    )
    saved.append(info)
    return saved
