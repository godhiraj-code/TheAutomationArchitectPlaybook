# Part VI exercises: Building and running a framework

## Chapter 17

### Exercise 17.1: Change a locator

In `demo_app/static/checkout.html`, rename the button id `place` to
`place-order`. Run `python -m pytest tests/test_ch20_saved_data.py`. It fails.
Fix it. How many files did you edit? Count the files a locator change would
touch if the tests used Selenium directly, as the starter in Exercise 17.3
does. Undo the rename when you are done.

### Exercise 17.2: Break a layer rule on purpose

Add `from labkit.core.waits import wait` to the top of
`tests/test_ch09_shadow_dom.py` and run
`python -m pytest tests/architecture`. What does the failure say? If a test
really needs a wait, where should that wait live?

### Exercise 17.3: Refactor a messy test

`exercises/starters/test_messy_order_history.py` usually passes. List
everything wrong with it, then rewrite it in the lab's layers. Use the API to
create the data.

## Chapter 18

### Exercise 18.1: Parallel runs

Time the default suite with no workers, then with `-n 2`, `-n 4` and
`-n auto`. Each worker starts its own demo app and SQLite file. Why does the
lab do that, instead of sharing one app between all workers?

### Exercise 18.2: Evidence after a failing CI run

Change `"Saved"` to `"Saved!"` in `tests/test_ch02_races.py`, run the suite
with `LAB_ARTIFACTS_DIR=ci-evidence`, and look in `ci-evidence/`. Then read
`.github/workflows/lab.yml` (at the repository root) and find the lines that make CI upload that folder
even when the tests fail. Undo the change.

### Exercise 18.3: Quarantine a flaky test

Pick `test_timeout_too_short_for_search` from the flaky demos. Quarantine it
under `docs/FLAKY_TEST_POLICY.md`: give it an owner, a deadline and a reason.
Then check three things: the default run skips it and the skip reason names
the owner, `--run-quarantined` runs it, and a deadline in the past turns it
into an error.

## Chapter 19

### Exercise 19.1: Estimate a lab feature

Your team wants a coupon code on the lab's checkout page: a coupon field, an
error message for a bad code, a way to create coupons for tests, and the
discount shown in the order history. Estimate the automation with the five
steps from Chapter 19. Then build it (or part of it) and fill in the
comparison table.

## Chapter 20

### Exercise 20.1: Check what checkout saved

Write a test that places an order through the checkout page, then checks the
database for exactly one paid order with the right total. Run it against
`checkout.html?bug=double` too. Does it catch the bug?

### Exercise 20.2: Read the plan

Use `labkit.core.database.Database.plan()` on the demo app's database to
compare a date filter written with `strftime` and one written as a range.
Then read the plan of the query that `OrderLedger.saved_orders()` uses. Which
table is searched with an index, and which is read in full?

## Chapter 21

### Exercise 21.1: Recovery must not hide the real error

Write a page object method that always raises
`StaleElementReferenceException`, decorate it with
`with_recovery(max_attempts=2, delay=0)`, and check that the original
exception, with its message, comes out after one logged recovery.

### Exercise 21.2: A budget for recoveries

The status page opens one alert. Call `StatusPage.message()` twice and count
the recovery log records. Turn that count into an assertion. Why is a
recovery that runs on every test a bug report?
