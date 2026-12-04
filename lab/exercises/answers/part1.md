# Part I worked answers

## Chapter 1

### Answer 1.1

Solution: `exercises/solutions/test_ch01_solutions.py::test_1_1_load_event_is_not_the_data`

```python
driver.get(base_url + "/delayed.html?delay=1500")
state = driver.execute_script(
    "return [document.readyState, document.querySelectorAll('#items li').length,"
    " document.getElementById('status').textContent];"
)
assert state == ["complete", 0, "Loading..."]
```

`document.readyState` is `"complete"`, so the load event has fired. Yet the
list is empty and the status still says `Loading...`. With the default page
load strategy, `driver.get()` waits for the load event and nothing more. The
page starts its `fetch` from the load handler, so the data arrives later. This
is the "NO STANDARD EVENT" line in the Chapter 1 loading timeline.

### Answer 1.2

Solution: `test_1_2_wait_for_the_outcome_instead`, and the page object
`TeamListPage.team_names()` in `labkit/business/pages.py`:

```python
def team_names(self) -> list[str]:
    self.el("#status").wait_for_text("items loaded")
    return [li.text for li in self.driver.find_elements(By.CSS_SELECTOR, "#items li")]
```

The test only says what it expects:

```python
page = TeamListPage(driver, base_url).open(delay=1500)
assert page.team_names() == ["Alpha", "Bravo", "Charlie", "Delta", "Echo"]
```

The wait is for the text that proves the data is on screen, `items loaded`.
It returns as soon as that text appears, so a fast page costs nothing, and the
15 second ceiling only matters when something is really wrong.

## Chapter 2

### Answer 2.1

| Demo | Error you will see | Category |
| --- | --- | --- |
| `test_list_read_right_after_load` | `AssertionError` (0 items, not 5) | Race: the test reads before the data arrives |
| `test_list_read_after_fixed_sleep` | `AssertionError`, some of the time | Race, hidden by a sleep. A slower API makes it worse (network variability) |
| `test_clickable_is_not_uncovered` | `ElementClickInterceptedException` | Race: the element is "clickable" but covered by an overlay |
| `test_click_before_handler_attached` | `TimeoutException` | Race: the handler is not attached yet, so the click is lost |
| `test_click_during_animation` | `ElementClickInterceptedException` | Animation interference |
| `test_timeout_too_short_for_search` | `TimeoutException` | Network variability: the timeout is shorter than the slowest response |

None of the demos is an outside dependency or resource contention. But every
demo that depends on timing (the sleep, the overlay, the animation, the short
timeout) fails more often on a busy CI machine. A slow CPU delays the test and
the page by different amounts, so a guess that was "usually enough" stops
being enough. That is why Chapter 2 says CI failures cluster when CI is busy.

Note that the handler demo fails every time, not some of the time, because
the late script always arrives at least 300 ms after the load event. A test
that always fails is easier to fix than a flaky one: start there.

### Answer 2.2

Solution: `exercises/solutions/flaky_tracker.py` and
`exercises/solutions/analyze_flaky.py`.

Two changes from the book's version were needed:

1. Each xdist worker writes its own file (`flaky_analysis.gw0.json`, and so
   on). Without that, two workers read and write the same file at the same
   time, and results get lost.
2. The test name drops the `[3-20]` part that `--count` adds, so the 20
   repeats are counted as one test.

```bash
python -m pytest -p exercises.solutions.flaky_tracker -m flaky_demo --count 20 -n 6
python exercises/solutions/analyze_flaky.py
```

One run on the machine this lab was built on printed:

```
test_click_before_handler_attached: 20 of 20 runs failed
  20x TimeoutException
test_click_during_animation: 9 of 20 runs failed
  9x ElementClickInterceptedException
test_clickable_is_not_uncovered: 14 of 20 runs failed
  14x ElementClickInterceptedException
test_list_read_after_fixed_sleep: 14 of 20 runs failed
  14x AssertionError
test_list_read_right_after_load: 20 of 20 runs failed
  20x AssertionError
test_timeout_too_short_for_search: 17 of 20 runs failed
  17x TimeoutException
```

(Paths shortened.) A second run gave different counts for the random ones,
for example 8 of 20 for the sleep test. Run it yourself: your counts will
differ, but the error type per test will not.

### Answer 2.3

Solution: `exercises/solutions/test_ch02_solutions.py`

```python
def test_2_3_controlled_latency_makes_the_race_fail_every_time(driver, base_url):
    with pytest.raises(ElementClickInterceptedException):
        naive_save(driver, base_url, delay=3000)

@pytest.mark.parametrize("delay", [0, 3000])
def test_2_3_the_fix_passes_at_both_ends(driver, base_url, delay):
    assert SaveSettingsPage(driver, base_url).open(delay=delay).save() == "Saved"
```

A failure you can force on every run is one you can debug, fix, and prove
fixed. A failure that comes one time in three needs many runs before you can
say anything, and a "fix" may only have changed the odds.

Building this answer found a real bug in the demo app itself: with
`delay=0`, the fade started in the same frame as the page, the browser never
fired `transitionend`, and the overlay stayed on the page forever, invisible
but still catching clicks. The fixed test failed at `delay=0` because it was
right: the button really was covered. The page now removes the overlay with a
timer. Testing the edges of a range finds bugs that the middle hides.

## Chapter 3

### Answer 3.1

Solution: `exercises/solutions/test_ch03_solutions.py`. Measured with
waitless 1.1.0 and headless Chrome:

| Page | Normal mode | Strict mode | Why |
| --- | --- | --- | --- |
| `search.html?delay=3000` | passes | passes | the fetch starts after a click, while Waitless is watching |
| `delayed.html?delay=1500` | fails (0 items) | fails | the fetch starts in the load handler, before Waitless has injected its tracker, so it is never counted |
| `modal.html?duration=900` | fails (`ElementNotInteractableException` on this run) | passes | normal mode does not wait for animations, strict mode does |
| `overlay.html?delay=2000` | fails | fails (`ElementClickInterceptedException`) | the overlay waits on a JavaScript timer. A timer is not a DOM change, a request or an animation |
| `race.html?delay=3000` | fails | fails | a script download is not a fetch or XHR request, so the page looks quiet while the handler is still on its way |

The delayed list row comes from how Waitless injects its tracker. Its source
(`waitless/engine.py` in version 1.1.0) runs it with `execute_script` on the
current page, after `driver.get()` returns.

The lesson is the one the chapter ends with: a quiet page is not proof of a
correct page. Waitless removed the guessing for two of five pages here. For
the other three, the app needs to say it is ready (the `data-ready` flag on
the race page), or the test needs to wait for the outcome. The default suite
keeps this as a test that documents the limit:
`tests/test_ch03_waitless.py::test_a_quiet_page_is_not_proof_that_the_app_is_ready`.

### Answer 3.2

Solution: `test_3_2_diagnostics_name_the_busy_signal`

```python
d = stabilize(raw_driver, config=StabilizationConfig(timeout=1))
d.get(base_url + "/search.html?delay=5000")
d.find_element(By.ID, "q").send_keys("pytest")
d.find_element(By.ID, "go").click()
with pytest.raises(StabilizationTimeout):
    d.find_element(By.ID, "status")
assert "pending_requests" in get_diagnostics(d)["blocking_factors"]
```

The search request is still open after one second, so the blocking factor is
`pending_requests`. If this were background polling that never ends, the
chapter's advice applies: raise `network_idle_threshold`.

## Chapter 4

### Answer 4.1

Solution: `exercises/solutions/test_ch04_solutions.py`

The unmasked comparison fails, because the clock in the header shows
milliseconds. On the machine this lab was built on, two loads differed in
0.018% of pixels in one run and 0.03% in another, which is enough to fail at
zero tolerance. The diff image in `snapshots/diffs/` shows only the clock. With `mask_css=["#clock"]`, the
difference drops to 0 and zero tolerance passes.

`VisualCheck.element_box()` in `labkit/core/visual.py` turns the element into
the `(x, y, width, height)` tuple that `exclude_regions` expects, so the mask
follows the element if the layout changes.

### Answer 4.2

Measured on the machine this lab was built on, with the clock masked:

| Method | Threshold | Measured difference | Caught? |
| --- | --- | --- | --- |
| pixel | 0.1 | 0.60% of pixels | yes |
| ssim | 5 | 0.60 (1 minus the SSIM score, in percent) | **no** |
| ssim | 0.1 | 0.60 | yes |
| phash | 5 | Hamming distance 18 | yes |

A button that moved 140 px and changed color is a real bug, but it is a small
part of a 1280 by 900 screenshot. SSIM at 5% lets it through. Because of this
measurement, the book's examples now use `threshold=0.1` for SSIM. Even that
is a starting point, not a safe default: tune it on your own pages, with a
known bug like this one, before you trust it. Comparing an
element screenshot instead of the whole page also makes small changes count
for more.
