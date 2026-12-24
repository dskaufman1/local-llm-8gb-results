import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from checkout import checkout_summary
from inventory import low_stock, reserve
from pricing import line_total, order_total
from queueing import OrderQueue


class PricingTests(unittest.TestCase):
    def test_percentage_discount(self):
        # 10% off 2 x $40.00 is $72.00 (a flat $10 off would give $70.00).
        self.assertEqual(line_total(40.00, 2, 10), 72.00)

    def test_no_discount(self):
        self.assertEqual(line_total(12.50, 4), 50.00)

    def test_rounding_half_up(self):
        # 2.675 must round half-up to 2.68.
        self.assertEqual(line_total(2.675, 1), 2.68)

    def test_discount_then_rounding(self):
        # 3 x 9.99 = 29.97; 15% off = 25.4745 -> 25.47.
        self.assertEqual(line_total(9.99, 3, 15), 25.47)

    def test_order_total(self):
        lines = [(40.00, 2, 10), (12.50, 4, 0)]
        self.assertEqual(order_total(lines), 122.00)


class InventoryTests(unittest.TestCase):
    def test_low_stock_includes_threshold(self):
        items = [
            {"name": "a", "stock": 3},
            {"name": "b", "stock": 5},
            {"name": "c", "stock": 9},
        ]
        self.assertEqual(low_stock(items, 5), ["a", "b"])

    def test_reserve_exact_remaining_stock(self):
        item = {"name": "a", "stock": 4}
        self.assertEqual(reserve(item, 4), 0)
        self.assertEqual(item["stock"], 0)

    def test_reserve_too_much_leaves_stock_unchanged(self):
        item = {"name": "a", "stock": 4}
        with self.assertRaises(ValueError):
            reserve(item, 5)
        self.assertEqual(item["stock"], 4)

    def test_reserve_partial(self):
        item = {"name": "a", "stock": 10}
        self.assertEqual(reserve(item, 3), 7)


class QueueTests(unittest.TestCase):
    def test_higher_priority_first(self):
        queue = OrderQueue()
        queue.add("low", priority=1)
        queue.add("high", priority=9)
        queue.add("mid", priority=5)
        self.assertEqual(queue.process_next(), "high")
        self.assertEqual(queue.process_next(), "mid")
        self.assertEqual(queue.process_next(), "low")

    def test_fifo_within_priority(self):
        queue = OrderQueue()
        queue.add("first", priority=5)
        queue.add("second", priority=5)
        queue.add("third", priority=5)
        self.assertEqual(
            [queue.process_next() for _ in range(3)],
            ["first", "second", "third"],
        )

    def test_empty_queue(self):
        self.assertIsNone(OrderQueue().process_next())


class CheckoutTests(unittest.TestCase):
    def test_checkout_with_discount_and_tax(self):
        # Discounted subtotal $72.00; 10% tax = $7.20; total $79.20.
        summary = checkout_summary([(40.00, 2, 10)], tax_percent=10)
        self.assertEqual(summary, {"subtotal": 72.00, "tax": 7.20, "total": 79.20})

    def test_checkout_no_tax(self):
        summary = checkout_summary([(12.50, 4, 0)])
        self.assertEqual(summary["total"], 50.00)


if __name__ == "__main__":
    unittest.main()
