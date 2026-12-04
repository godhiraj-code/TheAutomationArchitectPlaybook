"""Count failures per test and per error type (Chapter 2, Tool 1).

    python exercises/solutions/analyze_flaky.py [flaky_analysis*.json]
"""

import glob
import json
import sys
from collections import Counter, defaultdict

pattern = sys.argv[1] if len(sys.argv) > 1 else "flaky_analysis*.json"
runs = []
for path in glob.glob(pattern):
    with open(path) as f:
        runs.extend(json.load(f))

by_test = defaultdict(list)
for run in runs:
    by_test[run["test"]].append(run)

for test, results in sorted(by_test.items()):
    failed = [r for r in results if not r["passed"]]
    print(f"{test}: {len(failed)} of {len(results)} runs failed")
    for error_type, count in Counter(r["error_type"] for r in failed).most_common():
        print(f"  {count}x {error_type}")
