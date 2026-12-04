"""Worked answer for Chapter 15: does the assertion kill the mutant?

The checkout page has a built in mutant: ?bug=double sends the order twice.
A weak check survives it. An exact check kills it.
"""

from labkit.business import CheckoutPage


def place(driver, base_url, shop_api, bug=None):
    customer = shop_api.new_customer()
    page = CheckoutPage(driver, base_url)
    page.open(**({"bug": bug} if bug else {}))
    page.place_order(customer)
    return customer


def test_15_1_weak_check_lets_the_mutant_survive(driver, base_url, shop_api, ledger):
    customer = place(driver, base_url, shop_api, bug="double")
    assert len(ledger.saved_orders(customer)) > 0  # passes: the mutant survived


def test_15_1_exact_check_kills_the_mutant(driver, base_url, shop_api, ledger):
    customer = place(driver, base_url, shop_api, bug="double")
    rows = ledger.saved_orders(customer)
    assert rows != [("PAID", 2599)]  # the exact check would fail here: mutant killed
    assert rows == [("PAID", 2599), ("PAID", 2599)]


def test_15_1_exact_check_passes_on_the_real_app(driver, base_url, shop_api, ledger):
    customer = place(driver, base_url, shop_api)
    assert ledger.saved_orders(customer) == [("PAID", 2599)]
