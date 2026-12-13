import pytest

from legacy.pricing import calculate_order_total


def test_empty_local_order_has_zero_total():
    assert calculate_order_total([], "regular", None, "local") == 0


def test_nonpositive_quantities_do_not_reduce_the_total():
    items = [
        {"price": 50, "quantity": 0},
        {"price": 60, "quantity": -1},
        {"price": 90, "quantity": 1},
    ]

    assert calculate_order_total(items, "guest", None, "local") == 90


def test_nonpositive_prices_do_not_reduce_the_total():
    items = [
        {"price": -50, "quantity": 2},
        {"price": 0, "quantity": 1},
        {"price": 30, "quantity": 1},
    ]

    assert calculate_order_total(items, "guest", None, "local") == 30


@pytest.mark.parametrize(("quantity", "expected"), [(1, 10), (9, 90), (10, 95)])
def test_bulk_discount_starts_at_ten_items_in_one_line(quantity, expected):
    assert calculate_order_total([{"price": 10, "quantity": quantity}], "guest", None, "local") == (
        expected
    )


@pytest.mark.parametrize(
    ("customer", "subtotal", "expected"),
    [
        ("regular", 500, 500),
        ("regular", 600, 570),
        ("regular", 1000, 950),
        ("regular", 1200, 1080),
        ("vip", 500, 500),
        ("vip", 600, 540),
        ("vip", 1000, 900),
        ("vip", 1200, 1020),
        ("staff", 500, 500),
        ("staff", 600, 510),
        ("staff", 1000, 850),
        ("staff", 1200, 960),
        ("guest", 1200, 1200),
    ],
)
def test_customer_discount_uses_strict_thresholds(customer, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]

    assert calculate_order_total(items, customer, None, "local") == expected


def test_welcome_combines_with_customer_discount():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 541.5


@pytest.mark.parametrize(("subtotal", "expected"), [(300, 300), (320, 270)])
def test_spring_requires_a_total_above_300(subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]

    assert calculate_order_total(items, "guest", "SPRING", "local") == expected


def test_spring_threshold_uses_the_discounted_total():
    items = [{"price": 155, "quantity": 1}, {"price": 15, "quantity": 10}]

    assert calculate_order_total(items, "guest", "SPRING", "local") == 297.5


def test_unknown_promo_leaves_total_unchanged():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "guest", "MISSING", "local") == 600


@pytest.mark.parametrize(
    ("region", "subtotal", "expected"),
    [
        ("national", 800, 860),
        ("national", 810, 810),
        ("international", 800, 950),
        ("international", 810, 910),
        ("unknown", 810, 910),
    ],
)
def test_delivery_rates_change_above_800(region, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, region) == expected


def test_delivery_threshold_uses_total_after_promotions():
    items = [{"price": 820, "quantity": 1}]

    assert calculate_order_total(items, "guest", "WELCOME", "national") == 839
