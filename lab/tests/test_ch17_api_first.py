"""Chapter 17: seed data through the API, test only the UI part you care about."""

from labkit.business import OrdersPage


def test_order_history_lists_seeded_orders(driver, base_url, shop_api):
    customer = shop_api.new_customer()  # unique, so parallel workers never collide
    first = shop_api.place_order(customer, 1299)
    second = shop_api.place_order(customer, 4500)

    page = OrdersPage(driver, base_url).open_for(customer)
    assert page.order_ids() == [first, second]


def test_new_customer_has_no_orders(driver, base_url, shop_api):
    page = OrdersPage(driver, base_url).open_for(shop_api.new_customer())
    assert page.order_ids() == []
