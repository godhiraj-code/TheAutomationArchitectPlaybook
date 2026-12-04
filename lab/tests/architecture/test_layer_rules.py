"""Chapter 17: the layer table, turned into a check that runs every time.

    Layer           may import from labkit      must not import
    tests           labkit.business             labkit.core, labkit.infrastructure, selenium
    business        labkit.core                 labkit.infrastructure
    core            labkit.infrastructure       labkit.business
    infrastructure  (nothing above it)          labkit.core, labkit.business

Not checked: conftest.py (the composition root that wires the layers),
tests/flaky_demos (raw Selenium "before" code on purpose), tests/architecture
and tests/policy (they test the framework itself), and exercises/.
"""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

FORBIDDEN = {
    "labkit/business": ("labkit.infrastructure",),
    "labkit/core": ("labkit.business",),
    "labkit/infrastructure": ("labkit.core", "labkit.business"),
}
TEST_FORBIDDEN = ("labkit.core", "labkit.infrastructure", "selenium", "waitless", "visual_guard")
TEST_SKIP = {"flaky_demos", "architecture", "policy"}


def imported_modules(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
    return names


def violations(path: Path, forbidden: tuple[str, ...]) -> list[str]:
    return [
        f"{path.relative_to(ROOT)} imports {name}"
        for name in imported_modules(path)
        if any(name == bad or name.startswith(bad + ".") for bad in forbidden)
    ]


@pytest.mark.parametrize("layer", sorted(FORBIDDEN))
def test_framework_layers_only_import_downwards(layer):
    found = []
    for path in sorted((ROOT / layer).rglob("*.py")):
        found += violations(path, FORBIDDEN[layer])
    assert found == []


def test_tests_only_talk_to_the_business_layer():
    found = []
    for path in sorted((ROOT / "tests").rglob("test_*.py")):
        if TEST_SKIP.intersection(path.relative_to(ROOT / "tests").parts):
            continue
        found += violations(path, TEST_FORBIDDEN)
    assert found == []


def test_the_check_catches_a_violation(tmp_path):
    bad = tmp_path / "test_bad.py"
    bad.write_text("from selenium.webdriver.common.by import By\n", encoding="utf-8")
    assert imported_modules(bad) == ["selenium.webdriver.common.by"]
