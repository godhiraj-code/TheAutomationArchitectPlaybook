"""Worked answers for Chapters 5 and 6."""

import time

from labkit.business import AccountPage, ShopApi


def test_5_1_measure_what_the_form_login_costs(driver, base_url):
    api = ShopApi(base_url)

    start = time.perf_counter()
    AccountPage(driver, base_url).open().log_in_with_form("ada")
    form_seconds = time.perf_counter() - start

    driver.delete_all_cookies()
    start = time.perf_counter()
    page = AccountPage(driver, base_url).start_logged_in(api.session_for("ada"))
    assert page.signed_in_text() == "Signed in as ada"
    api_seconds = time.perf_counter() - start

    print(f"form login {form_seconds:.2f}s, API session {api_seconds:.2f}s")
    # The demo form waits 1.5 s on purpose, so the form path is always slower.
    assert form_seconds > 1.5 > api_seconds


def test_6_1_saved_state_goes_stale(driver, base_url, tmp_path):
    api = ShopApi(base_url)
    state = tmp_path / "ada.json"
    page = AccountPage(driver, base_url).start_logged_in(api.session_for("ada", ttl=2))
    assert page.signed_in_text() == "Signed in as ada"
    page.save_session(state)

    time.sleep(3)  # here a fixed wait is the point: we want the session to expire
    driver.delete_all_cookies()
    restored = AccountPage(driver, base_url).restore_session(state)
    # The cookie is restored, but the server no longer accepts it.
    assert restored.signed_in_text() == "You are logged out"
