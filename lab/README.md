# The Automation Architect's Playbook: companion lab

A small, runnable project that goes with the book
[The Automation Architect's Playbook](https://www.dhirajdas.dev/automation-book),
whose source is in the same repository as this lab.
It has three parts:

1. **A demo web app that misbehaves on purpose.** It runs on your own machine
   with the Python standard library. Each page shows one real cause of flaky
   tests: data that arrives after the load event, a loading overlay, a click
   handler that arrives late, an animation, a slow network call, and an
   unexpected alert.
2. **A test framework in the book's four layers** (Chapter 17), with a test
   suite that passes, and the naive "before" version of each flaky test next
   to the fixed one.
3. **Exercises with worked answers**, 41 in all, at least one for every
   chapter. Every answer that can be a test is one, and runs in CI.

Everything here is free and open, under the MIT license in the repository
root, like the book.

## Setup

You need Python 3.12 (other recent versions will probably work, but 3.12 is
what was tested), Google Chrome, and Git. Firefox is optional.

```bash
git clone https://github.com/godhiraj-code/TheAutomationArchitectPlaybook.git
cd TheAutomationArchitectPlaybook/lab
python -m venv .venv
# macOS or Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.lock.txt
```

Selenium Manager, which ships with Selenium, finds a matching driver for your
browser, so there is nothing else to download by hand. Run every command
below from the `lab` folder.

## Run the tests

```bash
python -m pytest                      # the default suite, one test at a time
python -m pytest -n auto              # the same suite on all CPU cores (pytest-xdist)
python -m pytest -m flaky_demo        # the "before" demos: these fail on purpose
python -m pytest exercises/solutions  # the worked answers to the exercises
```

The suite starts the demo app by itself, on a free port, once per worker.
You do not need to start anything first.

To click around the demo app yourself:

```bash
python -m demo_app --port 8000
# then open http://127.0.0.1:8000
```

Settings come from environment variables:

| Variable | Default | What it does |
| --- | --- | --- |
| `LAB_BROWSER` | `chrome` | `chrome` or `firefox` |
| `LAB_HEADLESS` | `1` | set to `0` to watch the browser |
| `LAB_BASE_URL` | empty | test an app you started yourself instead |
| `CHROME_ARGS` | empty | extra Chrome flags, separated by spaces |
| `LAB_ARTIFACTS_DIR` | `artifacts` | where screenshots and page HTML go when a test fails |
| `LAB_CHROME_BINARY`, `LAB_CHROMEDRIVER` | empty | use a specific Chrome or Chromium and driver |

Chapter 18 of the book uses `LAB_BROWSER` too. An earlier version used
`BROWSER`, but that is already a common system variable on Linux (Python's
`webbrowser` module reads it). On the machine this lab was built on, it was
set to a program path, which broke a fixture that read `BROWSER`.

## What is where

All paths are inside `lab/`, except the CI workflow, which GitHub requires at
the repository root.

```
demo_app/                  the app under test (standard library only)
  server.py                pages, JSON API, SQLite orders, login sessions,
                           a streaming chat reply
  static/                  one HTML page per flaky pattern, plus pages for
                           shadow DOM, plans, chat and alerts
  triage.py                a small AI feature (ticket triage) for Chapters 13 and 22
labkit/                    the framework, in four layers
  infrastructure/          config, driver factory, app server, failure evidence,
                           pytest fixtures, flaky test quarantine policy
  core/                    BaseElement, waits, recovery, API client, database,
                           saved browser state, visual checks
  business/                page objects and business services
tests/                     the test layer: intent and assertions only
  flaky_demos/             the naive "before" tests, excluded by default
  architecture/            checks that each layer imports only the one below
  policy/                  tests for the quarantine policy itself
conftest.py                the one place where the layers are wired together
exercises/                 exercises, worked answers, starters and solution tests
docs/FLAKY_TEST_POLICY.md  retry, report, quarantine, owner, deadline
Dockerfile                 run the suite in a container with Debian Chromium
../.github/workflows/lab.yml  CI: two browsers in parallel, a container job,
                           a nightly quarantine job
```

### The four layers

| Layer | Folder | May import | Example |
| --- | --- | --- | --- |
| Test | `tests/` | business only | `assert page.save() == "Saved"` |
| Business | `labkit/business/` | core | `SaveSettingsPage.save()` waits for the overlay, clicks, reads the result |
| Core | `labkit/core/` | infrastructure | `BaseElement.click()` waits until visible, enabled and not covered |
| Infrastructure | `labkit/infrastructure/` | nothing above | `DriverFactory.create()` reads `LAB_BROWSER` |

`tests/architecture/test_layer_rules.py` turns this table into a check that
runs with the suite. If a test imports Selenium or a core helper, it fails and
names the file.

### Before and after

| Pattern (chapter) | Naive test in `tests/flaky_demos/` | Fixed test |
| --- | --- | --- |
| Data after the load event (1) | `test_list_read_right_after_load`, `test_list_read_after_fixed_sleep` | `tests/test_ch01_delayed_load.py` |
| Covered by an overlay (2) | `test_clickable_is_not_uncovered` | `test_ch02_races.py::test_save_waits_for_overlay_to_go` |
| Handler attached late (2) | `test_click_before_handler_attached` | `test_ch02_races.py::test_subscribe_waits_for_app_ready` |
| Animation (2) | `test_click_during_animation` | `test_ch02_races.py::test_delete_waits_for_dialog_animation` |
| Slow network call (2) | `test_timeout_too_short_for_search` | `test_ch02_races.py::test_slow_search_gets_its_results` |

Each demo page picks a random delay unless the URL has `?delay=`, so most of
the naive tests fail only some of the time. In two runs of 20 rounds each on
the machine this lab was built on (headless Chrome 156, 6 workers), the
failure counts were:

| Naive test | Run 1 | Run 2 | Error |
| --- | --- | --- | --- |
| `test_list_read_right_after_load` | 20 of 20 | 20 of 20 | `AssertionError` (0 items, not 5) |
| `test_list_read_after_fixed_sleep` | 8 of 20 | 14 of 20 | `AssertionError` |
| `test_clickable_is_not_uncovered` | 7 of 20 | 14 of 20 | `ElementClickInterceptedException` |
| `test_click_before_handler_attached` | 20 of 20 | 20 of 20 | `TimeoutException` |
| `test_click_during_animation` | 10 of 20 | 9 of 20 | `ElementClickInterceptedException` |
| `test_timeout_too_short_for_search` | 11 of 20 | 17 of 20 | `TimeoutException` |

Your numbers will differ. That is the point of a flaky test.

## Libraries from the book

The lab uses four of the author's libraries, all published on PyPI and
checked to install and import cleanly with the pinned versions:

- `waitless` 1.1.0 (Chapter 3): `tests/test_ch03_waitless.py` and
  `exercises/solutions/test_ch03_solutions.py` show what it waits for and
  what it cannot see.
- `visual-guard` 0.2.1 (Chapter 4): `tests/test_ch04_visual.py` and
  `exercises/solutions/test_ch04_solutions.py`.
- `lumos-shadowdom` 0.2.1 (Chapter 10): `exercises/solutions/test_ch10_solutions.py`.
- `pytest-mockllm` 0.4.0 with its `openai` extra (Chapter 13):
  `exercises/solutions/test_ch13_solutions.py` and `test_ch22_solutions.py`.
  It brings in `pytest-asyncio`, so `pytest.ini` sets
  `asyncio_default_fixture_loop_scope`.

Everything else is plain Selenium, `openai` (only as the client the mock
replaces; no test calls a real model), Pillow, and pytest plugins from the
pytest project (`pytest-xdist`, `pytest-repeat`, `pytest-rerunfailures`).

## CI

`.github/workflows/lab.yml` (at the repository root) runs on pushes and pull
requests only when something under `lab/` or the workflow itself changes. It has three jobs:

- **browsers:** Chrome and Firefox as two parallel matrix jobs, each running
  the suite and the exercise solutions with `pytest -n auto` and no reruns,
  and uploading the JUnit file and any failure evidence even when tests fail.
  The Chapter 14 answer uses a Chrome flag, so it skips on Firefox.
- **container:** builds the `Dockerfile` and runs the suite inside it.
- **quarantine:** nightly and on demand, runs only quarantined tests with
  `--reruns 2` to measure them. It never blocks a merge.

See `docs/FLAKY_TEST_POLICY.md` for the rules behind the last job.

## Container

```bash
docker build -t playbook-lab .   # from the lab folder
docker run --rm --shm-size=1g -v "$PWD/artifacts:/lab/artifacts" playbook-lab
```

## Versions tested

Python 3.12.15, Selenium 4.54.0, pytest 9.2.0, Google Chrome 156.0.8078.47,
Firefox ESR 153.8.0, and Debian Chromium 156.0.8078.129 in the container,
on Debian 13, in December 2026.
