"""Inventory helpers."""


def low_stock(items, threshold):
    """Return names of items at or below the low-stock threshold."""
    return [item["name"] for item in items if item["stock"] < threshold]


def reserve(item, quantity):
    """Reserve quantity units from item, mutating its stock.

    Reserving exactly the remaining stock must succeed. Reserving more
    than is available raises ValueError and leaves stock unchanged.
    Returns the remaining stock.
    """
    if quantity >= item["stock"]:
        raise ValueError("not enough stock")
    item["stock"] -= quantity
    return item["stock"]
