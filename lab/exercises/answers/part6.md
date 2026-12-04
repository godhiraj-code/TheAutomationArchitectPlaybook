# Part VI worked answers

## Chapter 17

### Answer 17.1

One framework file: the locator `#place` lives only in `CheckoutPage` in
`labkit/business/pages.py`. Change it to `#place-order` there, and every
test and solution that places an order passes again, without being opened.
(This was checked while writing the answer: the checkout test failed after the
rename, and after the one line fix it passed, along with the Chapter 15
solutions that use the same page object.)

In the messy starter, the locator is written inline in the test. A suite of
tests written that way needs one edit per test that clicks the button, and it
is easy to miss one. That is the Chapter 17 "Try this": if a locator change
touches more than one file, move the locator down a layer.

### Answer 17.2

The failure names the file and the import:

```
assert ['tests/test_ch09_shadow_dom.py imports labkit.core.waits'] == []
```

A wait belongs to a business action, not to a test. If a test needs to wait
for something, add a page method that waits for it and returns the outcome,
as `SubscribePage.wait_until_ready()` does, and call that from the test. The
test still says what should happen; the page object knows how.

Solution: `exercises/solutions/test_ch17_solutions.py::test_17_2_the_layer_check_catches_a_test_that_reaches_down`
copies the rule check into a temporary folder next to a bad test and checks
that it fails with that message.

### Answer 17.3

What is wrong with the starter:

1. **It creates data through the UI.** Two checkouts through the browser just
   to test the history page. The API does it in milliseconds.
2. **Fixed sleeps.** Two seconds per order and two for the history page,
   about six seconds in all, even when the app answers in 300 ms. And still no
   guarantee, if the app is ever slower than the sleep.
3. **A shared, fixed email.** `qa@example.com` is used on every run. With
   parallel workers, or a second run against the same app, orders from other
   tests show up.
4. **A weak assertion.** `len(rows) >= 2` passes with three orders, or with
   someone else's orders. It does not check that these two orders are listed.
5. **Locators in the test.** See Answer 17.1.
6. **No URL encoding.** It builds `orders.html?email=` by hand. That works for
   this address, but an address with `+` in it, like the ones
   `unique_email()` makes, would arrive as a space. This exact bug was in the
   lab's own `BasePage.open()` while it was being built, and the API first test
   caught it. It now uses `urlencode`.

The refactored test (`test_17_3_refactored_order_history`):

```python
def test_17_3_refactored_order_history(driver, base_url, shop_api):
    customer = shop_api.new_customer()
    ids = [shop_api.place_order(customer, 2599) for _ in range(2)]
    assert OrdersPage(driver, base_url).open_for(customer).order_ids() == ids
```

One more trap, found while building the lab: the orders page first shows
`Loading orders...`. A wait for the text `orders` passes on that loading
message, before any row is there. `OrdersPage.order_ids()` waits for the final
text with a regular expression, `^\d+ orders$`, instead.

## Chapter 18

### Answer 18.1

Times on the machine this lab was built on (8 CPU cores, headless Chrome, the 34
tests the suite had then):

| Command | Time |
| --- | --- |
| `python -m pytest` | 42.6 s |
| `python -m pytest -n 2` | 22.7 s |
| `python -m pytest -n 4` | 13.7 s |
| `python -m pytest -n auto` (8 workers) | 11.0 s |

Most of the time is browsers starting and pages waiting, so workers help
until the machine runs out of cores. Expect smaller gains on a 2 core CI
runner.

Each xdist worker is a separate process, and session fixtures run once per
worker. So the `demo_app` fixture gives each worker its own server on a free
port, with its own SQLite file. No test can see another worker's orders or
sessions, and no test has to clean up after another. The lab still uses a
unique email per test, because tests in the same worker share an app. When
you test a shared environment instead (with `LAB_BASE_URL`), the unique data
is what keeps parallel runs safe.

### Answer 18.2

With the change, `test_save_waits_for_overlay_to_go` fails (twice, once per
parameter), and `ci-evidence/` gets a `.png`, a `.html` and a `.txt` for each
failure. The workflow lines that matter:

```yaml
      - name: Upload reports and failure evidence
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: results-${{ matrix.browser }}
          path: lab/artifacts/
```

The path starts with `lab/` because the workflow lives at the repository
root, and action inputs such as `path` do not follow the
`working-directory` setting that the `run` steps use.

`if: always()` runs the upload even after the test step failed. Without it,
GitHub Actions skips later steps after a failure, and the evidence is lost
with the runner. The JUnit file goes into the same folder, so one artifact
holds everything for that browser.

### Answer 18.3

```python
@pytest.mark.quarantine(owner="your-name", until="2027-01-31", reason="2 s wait, search takes up to 3.5 s")
def test_timeout_too_short_for_search(driver, base_url):
    ...
```

The demos are left out by default, so add `-m flaky_demo` to see this one:

```bash
python -m pytest -m flaky_demo -rs -k too_short
# SKIPPED ... quarantined until 2027-01-31, owner your-name: 2 s wait, search takes up to 3.5 s

python -m pytest -m flaky_demo -k too_short --run-quarantined
# runs it, and it fails or passes as before
```

Change `until` to a date in the past and run the first command again: the
test now errors with `quarantine expired on ... (owner your-name): fix, delete
or renew`. Remove `owner` and it errors with `quarantine marker is missing:
owner`.

The same three checks run in the default suite, with pytest's `pytester`, in
`tests/policy/test_quarantine_policy.py`.

## Chapter 19

### Answer 19.1

This uses the base hours and multipliers from Chapter 19, which the book says
are starting points. Your own numbers will differ.

**Steps 1 to 3: tasks, complexity and base hours**

| Task | Complexity | Base hours |
| --- | --- | --- |
| Coupon field on `CheckoutPage` | Form field, medium (validation) | 1h |
| Error message for a bad code | Modal or dialog, simple | 1h |
| API helper to create a coupon for a test | API integration, medium | 4h |
| Discount column in `OrdersPage` | Table or grid, simple | 2h |
| **Total** | | **8h** |

No task is over four hours, so the decomposition rule holds.

**Step 4: multipliers.** The lab pages have stable `id` attributes, so the
legacy multiplier does not apply. If you have worked through the lab, you have
done something similar before: × 0.8. 8 × 0.8 = 6.4 hours.

**Step 5: buffer.** Medium confidence (+40%): 6.4 × 1.4 = 8.96, so about 9
hours.

**Result:** 6 to 9 hours. It assumes the app team adds the coupon API, that
discounts are whole cents, and that no test needs a coupon that expires during
the run.

Keep the comparison table next to the plan:

| Task | Estimate | Actual | Why it differed |
| --- | --- | --- | --- |
| Coupon field | 1h | | |
| Error message | 1h | | |
| Coupon API helper | 4h | | |
| Discount column | 2h | | |

When you finish, divide the actual total by 6.4 (the estimate before the
buffer). Notice what the table leaves out: the tests themselves (valid code,
bad code, a total check in SQL as in Chapter 20). If those took most of your
time, that is the "why it differed" note, and a reason to add a row for test
cases to your own base table.

## Chapter 20

### Answer 20.1

This is `tests/test_ch20_saved_data.py`:

```python
def test_checkout_saves_exactly_one_paid_order(driver, base_url, shop_api, ledger):
    customer = shop_api.new_customer()
    CheckoutPage(driver, base_url).open().place_order(customer)
    assert ledger.saved_orders(customer) == [("PAID", 2599)]
```

Against `?bug=double`, the thank you text is the same, but the ledger has two
rows, so the exact check fails. The suite keeps that run as an `xfail` test
(`test_double_submit_bug_is_caught`). Answer 15.1 shows the weak version
that misses it.

Three habits from the chapter are all here: a unique customer per test, an
exact comparison of rows, and a query that filters by the customer it created.
The demo app gives each worker its own database file, so the lab has no
cleanup step; against a shared test database, delete by the ids you created.

### Answer 20.2

Solution: `exercises/solutions/test_ch20_solutions.py`. The demo app's schema
has the same `idx_orders_created` index as the chapter's example. With SQLite
3.53.1 (the version in Python 3.12.15 on the machine this lab was built on),
the `strftime` filter plan starts with `SCAN` and the range filter plan starts
with `SEARCH`, as the chapter says.

The ledger query's plan printed:

```
SEARCH u USING COVERING INDEX sqlite_autoindex_users_1 (email=?)
SCAN o
```

`users.email` is `UNIQUE`, so SQLite made an index for it and searches it.
`orders` has no index on `user_id`, so it is read in full. On a small test
table that does not matter. On a big shared test database, an index on
`orders(user_id)` (the chapter's "composite queries" pattern) would turn the
`SCAN` into a `SEARCH`. The test checks only the step types, because the exact
wording differs between SQLite versions.

## Chapter 21

### Answer 21.1

Solution: `exercises/solutions/test_ch21_solutions.py::test_21_1_the_original_error_comes_out_when_recovery_fails`

```python
class AlwaysStale:
    driver = None

    @with_recovery(max_attempts=2, delay=0)
    def message(self):
        raise StaleElementReferenceException("element is gone")

with pytest.raises(StaleElementReferenceException, match="element is gone"):
    AlwaysStale().message()
assert caplog.text.count("stale element") == 1
```

Two attempts means one logged recovery, then the original error, with its
original message. A recovery that swallowed it, or raised a new generic
error, would fail this test.

### Answer 21.2

Solution: `test_21_2_a_recovery_budget_makes_recoveries_visible`. The first
call meets the alert and recovers. The second has nothing to recover from.
So the budget is one recovery per page visit:

```python
assert len(recoveries(caplog)) == 1
```

A recovery that runs on every test means the "interruption" is part of the
app now. Maybe a new dialog appears on every page, and users see it too. The
suite stays green while it hides that. A budget makes the recovery visible:
when the count goes up, someone has to look.

A real finding from building the lab: the first version of the recovery test
opened the page and called `message()` at once. It passed on Chrome and failed
on Firefox, because the alert, opened by a zero delay timer, had not appeared
yet when Firefox ran the next command. `StatusPage.wait_for_session_warning()`
now waits for the alert, so the interruption is really there on every browser.
