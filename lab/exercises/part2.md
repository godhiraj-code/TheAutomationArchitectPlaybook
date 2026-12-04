# Part II exercises: Access

## Chapter 5

### Exercise 5.1: What does the login cost?

`account.html` has a login form that takes about 1.5 seconds, like a slow real
one. The demo app also has `POST /api/login`, which sets the same session
cookie. Time two ways to reach a logged in account page: through the form, and
by adding the API session cookie with `AccountPage.start_logged_in()`. Which
tests in a real suite still need the form?

## Chapter 6

### Exercise 6.1: A saved state goes stale

Log in with a session that lives 2 seconds (`shop_api.session_for("ada",
ttl=2)`), save the browser state with `AccountPage.save_session()`, wait 3
seconds, clear the cookies and restore the state. What does the page show?
What should a real suite do when a saved state has expired?

## Chapter 7

### Exercise 7.1: What a detector sees

Use only the lab's own app, which you are allowed to test. Open
`index.html` with the lab's normal driver and record, with
`execute_script`, the signals Chapter 7 lists: `navigator.webdriver`, the user
agent, `navigator.plugins.length`, `navigator.languages` and the WebGL
renderer. Save them as JSON. Do it in Chrome and in Firefox. Which signals
would tell a detector that this is automation? Then write two lines for your
team: the supported way to reach a protected test environment.

## Chapter 8

### Exercise 8.1: A baseline before any wrapper

Before you try any stealth tool, write down what you start from. On the lab
app, save a JSON record of the browser name and version, the driver version,
the Selenium version, the Python version and the headless setting, and save a
screenshot taken with plain WebDriver. Why must this baseline exist before
you change anything?
