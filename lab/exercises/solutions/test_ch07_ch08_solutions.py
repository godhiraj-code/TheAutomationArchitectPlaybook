"""Worked answers for Chapters 7 and 8, on the lab's own app (an environment
you are allowed to test). Nothing here tries to hide automation."""

import json
import platform

import selenium


SIGNALS = """
const gl = document.createElement('canvas').getContext('webgl');
let renderer = null;
if (gl) {
  const info = gl.getExtension('WEBGL_debug_renderer_info');
  renderer = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
}
return {webdriver: navigator.webdriver, userAgent: navigator.userAgent,
        plugins: navigator.plugins.length, languages: navigator.languages, webgl: renderer};
"""


def test_7_1_record_the_signals_a_detector_sees(driver, base_url, settings, tmp_path):
    driver.get(base_url + "/index.html")
    signals = driver.execute_script(SIGNALS)
    (tmp_path / "signals.json").write_text(json.dumps(signals, indent=2))
    print(json.dumps(signals, indent=2))
    # The WebDriver standard says navigator.webdriver is true under automation.
    assert signals["webdriver"] is True
    if settings.browser == "chrome" and settings.headless:
        assert "HeadlessChrome" in signals["userAgent"]


def test_8_1_version_record_and_plain_webdriver_baseline(driver, base_url, settings, tmp_path):
    driver.get(base_url + "/index.html")
    caps = driver.capabilities
    record = {
        "browser": caps.get("browserName"),
        "browser_version": caps.get("browserVersion"),
        "driver_version": (caps.get("chrome") or {}).get("chromedriverVersion", "").split(" ")[0]
        or caps.get("moz:geckodriverVersion"),
        "selenium": selenium.__version__,
        "python": platform.python_version(),
        "headless": settings.headless,
        "mode": "standard WebDriver, no stealth",
    }
    (tmp_path / "versions.json").write_text(json.dumps(record, indent=2))
    assert driver.save_screenshot(str(tmp_path / "baseline_standard_webdriver.png"))
    assert all(record[key] for key in ("browser", "browser_version", "driver_version", "selenium"))
