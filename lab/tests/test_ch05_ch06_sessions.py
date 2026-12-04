"""Chapters 5 and 6: test the login form once, start every other test logged in."""

from labkit.business import AccountPage


def test_login_form_works(driver, base_url):
    # The only test that pays for the slow form login.
    page = AccountPage(driver, base_url).open()
    assert page.log_in_with_form("ada") == "Signed in as ada"


def test_start_logged_in_with_an_api_session(driver, base_url, shop_api):
    page = AccountPage(driver, base_url).start_logged_in(shop_api.session_for("ada"))
    assert page.signed_in_text() == "Signed in as ada"


def test_saved_state_restores_user_and_local_storage(driver, base_url, tmp_path):
    state = tmp_path / "ada.json"
    first = AccountPage(driver, base_url).open()
    first.log_in_with_form("ada")
    first.save_session(state)

    driver.delete_all_cookies()
    driver.execute_script("localStorage.clear();")

    page = AccountPage(driver, base_url).restore_session(state)
    assert page.signed_in_text() == "Signed in as ada"  # check identity, not just "no login form"
    assert page.theme() == "dark"


def test_expired_session_shows_the_logged_out_page(driver, base_url, shop_api):
    page = AccountPage(driver, base_url).start_logged_in(shop_api.session_for("ada", ttl=-1))
    assert page.signed_in_text() == "You are logged out"
