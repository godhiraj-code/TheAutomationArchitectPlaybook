# Part III worked answers

## Chapter 9

### Answer 9.1

Solution: `exercises/solutions/test_ch09_solutions.py`

| Step | What it is |
| --- | --- |
| host 1 | `<profile-card id="card">` in the page |
| root 1 | its open shadow root, which holds `<name-badge>` |
| host 2 | `<name-badge class="badge">` |
| root 2 | its open shadow root, which holds the target |
| target | `button.follow` (and `span.name`, `p.state`) |

```python
host = driver.find_element(By.ID, "card")
inner_host = host.shadow_root.find_element(By.CSS_SELECTOR, "name-badge")
root = inner_host.shadow_root
assert root.find_element(By.CSS_SELECTOR, ".name").text == "Ada Lovelace"
```

`find_element` on a shadow root raises `NoSuchElementException` at once when
the target is missing. The test checks that it takes under 2 seconds. CSS
selectors from the document do not cross a shadow boundary, so the page level
`find_elements` returns an empty list. In the framework, all of this lives in
`ProfileCardPage` (`labkit/business/pages.py`), so a test only calls
`page.follow()`.

## Chapter 10

### Answer 10.1

Solution: `exercises/solutions/test_ch10_solutions.py`

1. `test_10_1_native_and_lumos_find_the_same_button` compares the two
   elements, and they are equal.
2. `test_10_1_missing_target_fails_within_the_timeout` asks for
   `button.unfollow` with `timeout=2`. Lumos raises `ElementNotFoundError`, and
   the test checks it took less than 5 seconds.
3. `test_10_1_late_component_native_fails_at_once_lumos_waits`: the native
   chain raises `NoSuchElementException` at once, because the inner
   `name-badge` is not there yet and `shadow_root.find_element` does not
   wait. Lumos keeps looking until the button appears.

So the native API is fine when you already know the component is ready. When
components arrive late, you need a wait around each step of the native
chain, or a tool that waits for the whole path, as Lumos does. The timeout
still matters: a wrong path must fail fast with a clear error.
