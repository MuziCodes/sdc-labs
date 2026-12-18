"""Lab 9 Task 4: Unit tests for ShoppingCart (reusing temu-clone cart)."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

_LAB9_DIR = str(Path(__file__).resolve().parent)
if _LAB9_DIR not in sys.path:
    sys.path.insert(0, _LAB9_DIR)

# pylint: disable=wrong-import-position
from task4_shopping_cart import ShoppingCart  # noqa: E402


class TestShoppingCartLab9(unittest.TestCase):
    """Lab 9 Task 4 rules for ShoppingCart."""

    def test_add_item_updates_quantity_and_totals(self) -> None:
        """Verify add_item accumulates quantity and computes total."""
        cart = ShoppingCart()
        self.assertEqual(cart.get_item_count(), 0)
        self.assertAlmostEqual(cart.get_total(), 0.0)

        cart.add_item("Notebook", 4.50, 2)
        cart.add_item("Pen", 1.25, 4)
        cart.add_item("Notebook", 4.50, 1)

        self.assertEqual(cart.get_item_count(), 7)
        self.assertAlmostEqual(cart.get_total(), 18.50)

    def test_remove_item_and_missing_item(self) -> None:
        """Verify item removal and KeyError for missing products."""
        cart = ShoppingCart()
        cart.add_item("Headphones", 30.00, 1)
        cart.remove_item("Headphones")
        self.assertEqual(cart.get_item_count(), 0)
        self.assertAlmostEqual(cart.get_total(), 0.0)

        with self.assertRaises(KeyError):
            cart.remove_item("NonExistentProduct")

    def test_apply_discount_valid_and_invalid(self) -> None:
        """Verify valid 0-100 discounts and ValueError outside range."""
        cart = ShoppingCart()
        cart.add_item("Keyboard", 50.00, 2)
        cart.apply_discount(15.0)
        self.assertAlmostEqual(cart.get_total(), 85.00)

        cart.apply_discount(0.0)
        self.assertAlmostEqual(cart.get_total(), 100.00)

        cart.apply_discount(100.0)
        self.assertAlmostEqual(cart.get_total(), 0.00)

        for invalid_pct in [-0.1, 100.1, True, float("nan"), float("inf")]:
            with self.assertRaises(ValueError):
                cart.apply_discount(invalid_pct)

    def test_invalid_add_item_inputs(self) -> None:
        """Verify invalid item names, prices, and quantities raise errors."""
        cart = ShoppingCart()
        with self.assertRaises(TypeError):
            cart.add_item(123, 10.0, 1)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            cart.add_item("", 10.0, 1)
        with self.assertRaises(ValueError):
            cart.add_item("Free", 0.0, 1)
        with self.assertRaises(ValueError):
            cart.add_item("Negative", -5.0, 1)
        for bad_price in [float("inf"), float("-inf"), float("nan")]:
            with self.assertRaises(ValueError):
                cart.add_item("NonFinitePrice", bad_price, 1)
        with self.assertRaises(ValueError):
            cart.add_item("ZeroQty", 10.0, 0)
        with self.assertRaises(ValueError):
            cart.add_item("NegQty", 10.0, -2)
        with self.assertRaises(ValueError):
            cart.add_item("BoolQty", 10.0, True)
        with self.assertRaises(TypeError):
            cart.add_item("BoolPrice", True, 1)


if __name__ == "__main__":
    unittest.main()
