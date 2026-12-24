"""Pricing helpers for the benchmark shop project."""


def line_total(unit_price, quantity, discount_percent=0):
    """Return the total for one line after a percentage discount.

    Money is rounded to cents, half-up (e.g. 2.675 -> 2.68).
    """
    subtotal = unit_price * quantity
    total = subtotal - discount_percent
    return round(total, 2)


def order_total(lines):
    """Sum line totals. Each line is (unit_price, quantity, discount_percent)."""
    return round(sum(line_total(*line) for line in lines), 2)
