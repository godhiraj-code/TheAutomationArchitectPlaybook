# Flaky test policy

A flaky test is one that passes and fails on the same code. This policy says
what the team does when one shows up. The lab enforces the parts that code
can enforce (`labkit/infrastructure/quarantine.py`), and the nightly CI job
collects the evidence.

## 1. Report: keep the first failure

- The pull request job runs **without reruns**. A retry that turns red into
  green hides the one piece of evidence you need.
- Every failing browser test saves a screenshot, the page HTML, the URL and the
  browser version to `artifacts/`. CI uploads that folder even when tests fail.
- Open an issue with the failing run link, the error type, and the evidence.

## 2. Classify before you fix

Use the five categories from Chapter 2: race condition, network variability,
animation interference, outside dependency, resource contention. Run the test
many times with the tracker from Exercise 2.2 to see the error types:

```bash
python -m pytest -p exercises.solutions.flaky_tracker path/to/test.py --count 20
python exercises/solutions/analyze_flaky.py
```

## 3. Quarantine, with an owner and a deadline

If the fix will take more than a day, quarantine the test instead of deleting
it or adding a retry:

```python
@pytest.mark.quarantine(owner="your-name", until="2027-01-31", reason="overlay race, issue 42")
def test_something():
    ...
```

The plugin enforces these rules:

| Rule | What happens |
| --- | --- |
| The marker has an owner, a deadline (YYYY-MM-DD) and a reason | the test is skipped in normal runs, and the skip reason shows all three |
| Any of the three is missing | the test errors, so nobody can quarantine without a name and a date |
| The deadline has passed | the test errors until someone fixes it, deletes it, or renews the date in a reviewed change |
| `--run-quarantined` is given | quarantined tests run (the nightly job does this) |

## 4. Retry only to measure

The nightly `quarantine` job runs only quarantined tests with `--reruns 2`.
`-rR` lists every rerun in the log, so the team can see whether a test is
getting better or worse. The job has `continue-on-error: true` and never
blocks a merge.

## 5. Fix, then remove the marker

A fix is done when the test passes many times in a row with the tracker (for
example 50 rounds) and the cause is written in the issue. Then remove the
marker in the same pull request as the fix.
