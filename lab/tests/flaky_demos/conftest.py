"""Every test in this folder is a "before" example and fails on purpose,
some or all of the time. They are marked flaky_demo and left out of the
default run by pytest.ini. Run them with:

    python -m pytest -m flaky_demo

These files use raw Selenium on purpose, to show the code a reader is
likely to have today. The layer check skips this folder for that reason.
"""

import pytest


def pytest_collection_modifyitems(items):
    for item in items:
        if "flaky_demos" in str(item.path):
            item.add_marker(pytest.mark.flaky_demo)
