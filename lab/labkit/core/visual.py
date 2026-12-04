"""Visual checks with Visual Guard (Chapter 4), with masks taken from elements."""

from __future__ import annotations

from pathlib import Path

from selenium.webdriver.common.by import By
from visual_guard import VisualTester


class VisualCheck:
    def __init__(self, baseline_dir: Path, snapshot_dir: Path):
        self.tester = VisualTester(baseline_dir=str(baseline_dir), snapshot_dir=str(snapshot_dir))
        self.snapshot_dir = Path(snapshot_dir)

    @staticmethod
    def element_box(driver, css: str) -> tuple[int, int, int, int]:
        """(x, y, width, height) of an element, for exclude_regions.
        On high DPI screens, multiply by window.devicePixelRatio."""
        r = driver.find_element(By.CSS_SELECTOR, css).rect
        return (int(r["x"]), int(r["y"]), int(r["width"]), int(r["height"]))

    def matches(self, driver, name: str, mask_css=(), method="ssim", threshold=5) -> bool:
        regions = [self.element_box(driver, css) for css in mask_css]
        return self.tester.assert_matches(
            driver, name, method=method, threshold=threshold, exclude_regions=regions
        )

    def diff_path(self, name: str) -> Path:
        return self.snapshot_dir / "diffs" / f"{name}_diff.png"
