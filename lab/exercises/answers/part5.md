# Part V worked answers

## Chapter 14

### Answer 14.1

Solution: `exercises/solutions/test_ch14_solutions.py` (Chrome only; it
skips on Firefox, because the flag is a Chrome flag)

What the lab measured, with a 1280 pixel wide window:

| | Scale 1 | Scale 1.5 |
| --- | --- | --- |
| `devicePixelRatio` | 1 | 1.5 |
| Screenshot width | 1280 | 1920 |
| Button x in CSS pixels | 49 | 48.67 |
| Button x in screen pixels | 49 | 73 |

The page layout stays the same, to within a pixel. The screen pixels do not:
a click saved at x = 49 now lands 24 pixels to the left of the button. That
is exactly what an image or coordinate tool sees on a remote desktop, where
there is no page layout to ask. Multiplying the saved position by the scale
ratio (49 x 1.5 = 73.5) finds the button again, which is what the chapter
says Visual Sonar does with the scale saved in `wvd_map.json`. It also warns
when the resolution changed by more than 5 percent, because a ratio cannot
fix a layout that moved.

The test saves a screenshot, the page HTML and the browser versions for the
second scale, with the lab's `save_failure_evidence`. On a real remote
desktop, keep the same evidence for each scale you support.

## Chapter 15

### Answer 15.1

Solution: `exercises/solutions/test_ch15_solutions.py`

On the mutant, the database has two rows: `[("PAID", 2599), ("PAID", 2599)]`.
`len(rows) > 0` passes, so the mutant survives. The exact check fails, so it
kills the mutant. On the real page, the exact check passes. This is why the
default suite uses the exact check, and why
`tests/test_ch20_saved_data.py::test_double_submit_bug_is_caught` is an
`xfail` test: with `xfail_strict = true` in `pytest.ini`, if the check ever
stops catching the bug, the run fails.

## Chapter 16

### Answer 16.1

Solution: `exercises/solutions/test_ch16_solutions.py`, which uses pytest's
own `pytester` to run a failing test in a separate folder, so the solution
file itself passes.

For each failing browser test, the `driver` fixture in
`labkit/infrastructure/pytest_plugin.py` saves three files named after the
test:

- a `.png` screenshot,
- the page `.html`, so you can search the DOM later,
- a `.txt` file with the URL and the browser name and version.

If an alert is open, it saves the alert text first and closes it, because an
open alert blocks screenshots. In CI, `actions/upload-artifact` keeps the
folder for 14 days, even when tests fail (`if: always()`).

The chapter's tool, pytest-glow-report, builds an HTML report from the same
kind of evidence. The lab keeps to plain files so it has fewer dependencies.
