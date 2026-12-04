"""The retry analysis plugin from Chapter 2 (Tool 1), as a file you load with -p.

    python -m pytest -p exercises.solutions.flaky_tracker -m flaky_demo --count 20
    python exercises/solutions/analyze_flaky.py

Changes from the book's version: the results file name can be set with
FLAKY_RESULTS, each xdist worker writes its own file so workers never
overwrite each other, and the test id includes the file.
"""

import json
import os
from datetime import datetime

import pytest


def _results_file():
    base = os.environ.get("FLAKY_RESULTS", "flaky_analysis.json")
    worker = os.environ.get("PYTEST_XDIST_WORKER")
    return base if not worker else base.replace(".json", f".{worker}.json")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if call.when != "call":
        return
    name = item.nodeid.split("[")[0]  # group the --count repeats under one name
    result = {
        "test": name,
        "timestamp": datetime.now().isoformat(),
        "passed": report.passed,
        "duration": report.duration,
        "error_type": call.excinfo.typename if report.failed and call.excinfo else None,
    }
    path = _results_file()
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        data = []
    data.append(result)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
