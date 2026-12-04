# Part I exercises: Foundations

Start the demo app with `python -m demo_app --port 8000` if you want to watch
a page in your own browser while you work.

## Chapter 1

### Exercise 1.1: The load event is not the data

Open `http://127.0.0.1:8000/delayed.html?delay=1500`. Write a test that opens
the page with `driver.get()` and then, with one `execute_script` call, reads
three things: `document.readyState`, the number of `#items li` elements, and
the text of `#status`.

Before you run it, write down what you expect. Then run it. What does the
result tell you about what `driver.get()` waited for?

### Exercise 1.2: Wait for the outcome

`tests/flaky_demos/test_flaky_patterns.py::test_list_read_right_after_load`
fails every time. Write a version that passes every time, at any delay from 0
to 1500 ms, without `time.sleep`. Use only the business layer in your test.

## Chapter 2

### Exercise 2.1: Classify the six demos

Run the demos a few times:

```bash
python -m pytest -m flaky_demo --count 5 -n 4
```

For each of the six tests, write down the error type you see and which of the
book's five categories it belongs to (race condition, network variability,
animation interference, outside dependency, resource contention). Which demo
would fail more often on a busy CI machine, and why?

### Exercise 2.2: Run the tracker

Chapter 2 has a `conftest.py` that records every result to a JSON file, and a
script that counts failures per test and per error type. Turn it into a plugin
file you load with `-p`, run all six demos 20 times in parallel, and count the
failures. Watch out: with `-n`, several workers write at the same time.

### Exercise 2.3: Reproduce a race with controlled latency

The overlay page takes `?delay=MS`. Write one test that makes the naive
overlay click fail **every** time, and one test that shows the fixed
`SaveSettingsPage.save()` passing at both ends of the range (0 and 3000 ms).
Why is a forced failure more useful than a test that fails one time in three?

## Chapter 3

### Exercise 3.1: What does Waitless see?

Wrap a driver with `waitless.stabilize()` and try each demo page with no waits
of your own. Pin each delay so the result does not change between runs. Fill
in this table:

| Page | Normal mode | Strict mode | Why |
| --- | --- | --- | --- |
| `search.html?delay=3000` (fetch after a click) | | | |
| `delayed.html?delay=1500` (fetch in the load handler) | | | |
| `modal.html?duration=900` (animation) | | | |
| `overlay.html?delay=2000` (timer, then fade) | | | |
| `race.html?delay=3000` (script loads late) | | | |

### Exercise 3.2: Read the diagnostics

Set `StabilizationConfig(timeout=1)`, start a search with `?delay=5000`, and
catch `StabilizationTimeout`. Use `get_diagnostics()` to find which signal was
still busy.

## Chapter 4

### Exercise 4.1: Find the dynamic area

Load `visual.html` twice and compare with `method="pixel", threshold=0`. Does
it pass? Look at the diff image. Then mask the area that changed and compare
again with zero tolerance.

### Exercise 4.2: Pick a method and a threshold

`visual.html?bug=css` moves the Buy button 140 px to the right and turns it
red. Save a baseline of the normal page, then compare the bug page with each
of these settings, with the clock masked. Which ones catch the bug?

| Method | Threshold |
| --- | --- |
| pixel | 0.1 (Visual Guard's default) |
| ssim | 5 (the value the book's examples used before this lab) |
| ssim | 0.1 |
| phash | 5 |
