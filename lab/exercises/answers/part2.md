# Part II worked answers

## Chapter 5

### Answer 5.1

Solution: `exercises/solutions/test_ch05_ch06_solutions.py::test_5_1_measure_what_the_form_login_costs`

The test prints both times (run with `-s` to see them) and checks that the
form path takes more than 1.5 seconds and the API path less. The demo form
waits 1.5 seconds on purpose, so that check holds on any machine. Multiply the
difference by the number of tests that only need to be logged in, and you
have the cost the chapter talks about.

One browser difference showed up here. The cookie from the API has
`SameSite=Lax`, and the first version of `ApiClient.login()` passed it to
`driver.add_cookie()` without that attribute. Chrome accepted it. Firefox
treated it as `SameSite=None` and refused it, because such a cookie must be
`Secure` and the demo app runs on plain http. Copy every attribute the server
sets when you inject a cookie.

Only the tests that are about login should use the form: the happy path,
wrong password, locked account, and so on. In the lab that is one test,
`tests/test_ch05_ch06_sessions.py::test_login_form_works`. Every other test
starts logged in.

## Chapter 6

### Answer 6.1

Solution: `test_6_1_saved_state_goes_stale`

The page shows `You are logged out`. The cookie was restored, but the server
no longer accepts the session behind it. A restored state that "loads without
error" proves nothing; check who is signed in, as
`test_saved_state_restores_user_and_local_storage` does with
`Signed in as ada`.

This cookie has no expiry date of its own: the server ended the session.
The chapter's Teleport example drops cookies whose own expiry has passed and
raises `ExpiredSessionError` when all of them have, but it cannot know that a
server ended a session early. So check freshness before you use a state (the
chapter reads the saved time with `get_state_info`), check identity after you
restore it, and when it is stale, log in once more and save a new one instead
of failing every test that uses it. The expired case also
deserves its own test, which the lab has:
`test_expired_session_shows_the_logged_out_page`.

Note that the lab saves and restores state with plain Selenium
(`labkit/core/browser_state.py`). Cookies can only be added on a page of
their own domain, so `restore_state()` opens a page on the app first, as the
chapter's deep dive explains.

## Chapter 7

### Answer 7.1

Solution: `exercises/solutions/test_ch07_ch08_solutions.py::test_7_1_record_the_signals_a_detector_sees`

What the lab recorded (Chrome 156 and Firefox 153, headless, on Linux):

| Signal | Chrome | Firefox |
| --- | --- | --- |
| `navigator.webdriver` | `true` | `true` |
| User agent | contains `HeadlessChrome/156.0.0.0` | a normal `Firefox/153.0` string |
| `navigator.plugins.length` | 5 | 5 |
| `navigator.languages` | `en-US`, `en` | `en-US`, `en` |
| WebGL renderer | SwiftShader, a software renderer | `llvmpipe, or similar` |

`navigator.webdriver` is `true` in both browsers, because the WebDriver
standard requires it. Headless Chrome also says so in its user agent, and
both show a software renderer instead of a real graphics card. Five plugins
matches what the chapter says for current Chrome, so that signal alone no
longer gives headless away. The test checks only the parts that hold on any
machine: `webdriver` is `true`, and headless Chrome's user agent contains
`HeadlessChrome`. Your own values will differ with versions and hardware, so
record them instead of copying these.

The supported access path is a decision, not code. For example: "Test
environments turn off bot protection for our test accounts, or allow our CI
addresses. We do not try to get past protection on sites we do not own."

## Chapter 8

### Answer 8.1

Solution: `test_8_1_version_record_and_plain_webdriver_baseline`

The test reads the versions from `driver.capabilities` (Chrome reports
`chrome.chromedriverVersion`, Firefox reports `moz:geckodriverVersion`),
adds `selenium.__version__` and the Python version, and saves the record next
to a plain WebDriver screenshot. It fails if any version is missing.

The baseline matters because a wrapper changes many things at once. Without a
record of what plain WebDriver did on the same versions, you cannot tell
whether a later change came from the wrapper, from a browser update or from
the site. When a result changes, compare the two records first.
