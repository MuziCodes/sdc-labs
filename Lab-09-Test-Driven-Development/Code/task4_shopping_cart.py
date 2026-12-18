"""Lab 9 Task 4: ShoppingCart integration reusing temu-clone's domain cart."""

from __future__ import annotations

import os
from pathlib import Path
import sys


def _ensure_temu_clone_on_path() -> Path:
    """Resolve and add ``temu-clone`` root to ``sys.path``."""
    env_root = os.environ.get("TEMU_CLONE_ROOT")
    if env_root:
        candidate = Path(env_root).resolve()
        if (candidate / "backend").is_dir():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            return candidate

    for parent in Path(__file__).resolve().parents:
        candidate = parent / "temu-clone"
        if (candidate / "backend").is_dir():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            return candidate

    raise ImportError("Could not locate temu-clone/backend directory.")


_ensure_temu_clone_on_path()

# pylint: disable=wrong-import-position
from backend.domain.cart import ShoppingCart  # noqa: E402

__all__ = ["ShoppingCart"]


def main() -> None:
    """Demonstrate temu-clone ShoppingCart operations for Lab 9 Task 4."""
    cart = ShoppingCart()
    cart.add_item("Wireless Mouse", 15.00, 2)
    cart.add_item("USB-C Cable", 5.00, 3)
    cart.add_item("Wireless Mouse", 15.00, 1)
    print("Item count before removal:", cart.get_item_count())
    print("Subtotal ($):", f"{cart.get_total():.2f}")

    cart.remove_item("USB-C Cable")
    cart.apply_discount(20.0)
    print("Item count after removal :", cart.get_item_count())
    print("Total after 20% off ($):", f"{cart.get_total():.2f}")


if __name__ == "__main__":
    main()
