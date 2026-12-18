"""Lab 9 Task 3: BankAccount class with strict transaction validation."""

from __future__ import annotations

import math


def _validate_positive_amount(amount: float, operation: str) -> float:
    """Validate that transaction ``amount`` is finite, numeric, and > 0."""
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise TypeError(f"{operation} amount must be an int or float.")
    numeric = float(amount)
    if not math.isfinite(numeric):
        raise ValueError(f"{operation} amount must be finite.")
    if numeric <= 0.0:
        raise ValueError(f"{operation} amount must be greater than zero.")
    return numeric


class BankAccount:
    """Simple customer bank account starting with a zero balance."""

    def __init__(self) -> None:
        """Initialize a new BankAccount with zero balance."""
        self._balance: float = 0.0

    def deposit(self, amount: float) -> None:
        """Add a positive finite ``amount`` to the account balance."""
        valid_amount = _validate_positive_amount(amount, "Deposit")
        self._balance += valid_amount

    def withdraw(self, amount: float) -> None:
        """Deduct a positive finite ``amount`` without overdrawing."""
        valid_amount = _validate_positive_amount(amount, "Withdrawal")
        if valid_amount > self._balance:
            raise ValueError("Insufficient funds for withdrawal.")
        self._balance -= valid_amount

    def get_balance(self) -> float:
        """Return the current account balance."""
        return self._balance
