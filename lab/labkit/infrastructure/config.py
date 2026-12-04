"""All settings come from environment variables, so CI and laptops differ
only in their inputs, never in code (Chapter 18).

Chapter 18 uses a variable called BROWSER. The lab uses LAB_BROWSER instead,
because BROWSER is already a common system variable on Linux (Python's
webbrowser module reads it, for example), and a machine that sets it to a
program path would break the suite.

    LAB_BROWSER        chrome (default) or firefox
    LAB_HEADLESS       1 (default) or 0 to watch the browser
    LAB_BASE_URL       use an app you started yourself; empty starts one per worker
    CHROME_ARGS        extra Chrome flags, separated by spaces
    LAB_ARTIFACTS_DIR  where failure evidence goes (default: artifacts)
    LAB_CHROME_BINARY  a Chrome or Chromium program to use (optional)
    LAB_CHROMEDRIVER   a chromedriver program to use (optional; Selenium
                       Manager finds one when this is empty)
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _flag(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    browser: str = "chrome"
    headless: bool = True
    base_url: str | None = None
    chrome_args: list[str] = field(default_factory=list)
    artifacts_dir: Path = Path("artifacts")
    window_size: tuple[int, int] = (1280, 900)
    chrome_binary: str | None = None
    chromedriver: str | None = None

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            browser=os.environ.get("LAB_BROWSER", "chrome").strip().lower(),
            headless=_flag("LAB_HEADLESS", True),
            # Point the suite at an app you started yourself with
            # "python -m demo_app". Empty means each worker starts its own.
            base_url=os.environ.get("LAB_BASE_URL") or None,
            # Extra Chrome flags, for example in a container:
            # CHROME_ARGS="--no-sandbox --disable-dev-shm-usage"
            chrome_args=os.environ.get("CHROME_ARGS", "").split(),
            artifacts_dir=Path(os.environ.get("LAB_ARTIFACTS_DIR", "artifacts")),
            chrome_binary=os.environ.get("LAB_CHROME_BINARY") or None,
            chromedriver=os.environ.get("LAB_CHROMEDRIVER") or None,
        )
