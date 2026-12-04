"""Chapter 20: the thank you page is not proof. Check what was saved."""

import pytest

from labkit.business import CheckoutPage


def test_checkout_saves_exactly_one_paid_order(driver, base_url, shop_api, ledger):
    customer = shop_api.new_customer()
    CheckoutPage(driver, base_url).open().place_order(customer)
    assert ledger.saved_orders(customer) == [("PAID", 2599)]


@pytest.mark.xfail(reason="?bug=double sends the order twice; this check must catch it")
def test_double_submit_bug_is_caught(driver, base_url, shop_api, ledger):
    customer = shop_api.new_customer()
    page = CheckoutPage(driver, base_url).open(bug="double")
    assert page.place_order(customer).startswith("Thank you")  # the screen looks fine
    assert ledger.saved_orders(customer) == [("PAID", 2599)]
