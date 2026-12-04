"""Worked answer for Chapter 16: fail on purpose, then check the evidence.

pytester runs a small failing test in a separate folder with the lab's
plugin, so this file itself passes.
"""

FAILING_TEST = """
from selenium.webdriver.common.by import By

def test_fails_on_purpose(driver, base_url):
    driver.get(base_url + "/checkout.html")
    assert driver.find_element(By.ID, "result").text == "Thank you"
"""


def test_16_1_a_failure_leaves_screenshot_html_and_versions(pytester, monkeypatch):
    artifacts = pytester.path / "evidence"
    monkeypatch.setenv("LAB_ARTIFACTS_DIR", str(artifacts))
    pytester.makepyfile(FAILING_TEST)
    result = pytester.runpytest("-p", "labkit.infrastructure.pytest_plugin",
                                "-o", "asyncio_default_fixture_loop_scope=function")
    result.assert_outcomes(failed=1)

    files = sorted(p.suffix for p in artifacts.iterdir())
    assert files == [".html", ".png", ".txt"]
    info = next(artifacts.glob("*.txt")).read_text()
    assert "browser=" in info and "url=" in info
