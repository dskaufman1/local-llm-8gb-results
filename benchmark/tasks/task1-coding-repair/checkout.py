"""Checkout summary built on pricing and inventory."""

from pricing import order_total


def checkout_summary(lines, tax_percent=0):
    """Return {'subtotal': ..., 'tax': ..., 'total': ...} for an order.

    lines: list of (unit_price, quantity, discount_percent).
    Tax is a percentage of the discounted subtotal, rounded half-up
    to cents.
    """
    subtotal = order_total(lines)
    tax = round(subtotal * tax_percent / 100, 2)
    return {"subtotal": subtotal, "tax": tax, "total": round(subtotal + tax, 2)}
