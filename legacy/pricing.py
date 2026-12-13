"""Розрахунок вартості замовлення з урахуванням знижок і доставки."""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05
CUSTOMER_LOWER_THRESHOLD = 500
CUSTOMER_UPPER_THRESHOLD = 1000
CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}
WELCOME_DISCOUNT = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50
DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
REDUCED_INTERNATIONAL_DELIVERY = 100


def _items_subtotal(items):
    subtotal = 0
    for item in items:
        quantity = item["quantity"]
        if not quantity > 0:
            continue
        price = item["price"]
        if not price > 0:
            continue

        line_total = price * quantity
        if quantity >= BULK_QUANTITY:
            line_total -= line_total * BULK_DISCOUNT
        subtotal += line_total
    return subtotal


def _apply_customer_discount(total, customer_type):
    for known_type, (lower_rate, upper_rate) in CUSTOMER_DISCOUNTS.items():
        if customer_type == known_type:
            if total > CUSTOMER_UPPER_THRESHOLD:
                return total - total * upper_rate
            if total > CUSTOMER_LOWER_THRESHOLD:
                return total - total * lower_rate
            break
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        total -= total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        total -= SPRING_DISCOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > DELIVERY_THRESHOLD else NATIONAL_DELIVERY
    if total > DELIVERY_THRESHOLD:
        return REDUCED_INTERNATIONAL_DELIVERY
    return INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    subtotal = _items_subtotal(items)
    total = _apply_customer_discount(subtotal, customer_type)
    total = _apply_promo(total, promo_code)
    total += _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
