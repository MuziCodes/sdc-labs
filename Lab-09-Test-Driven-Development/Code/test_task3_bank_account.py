"""Lab 9 Task 3: Unit tests for BankAccount."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

_LAB9_DIR = str(Path(__file__).resolve().parent)
if _LAB9_DIR not in sys.path:
    sys.path.insert(0, _LAB9_DIR)

# pylint: disable=wrong-import-position
from task3_bank_account import BankAccount  # noqa: E402


class TestBankAccount(unittest.TestCase):
    """TDD suite for BankAccount transaction rules."""

    def test_initial_balance_and_valid_transactions(self) -> None:
        """Verify zero initial balance and valid deposit/withdrawals."""
        account = BankAccount()
        self.assertEqual(account.get_balance(), 0.0)

        account.deposit(100)
        self.assertAlmostEqual(account.get_balance(), 100.0)

        account.deposit(25.50)
        self.assertAlmostEqual(account.get_balance(), 125.50)

        account.withdraw(40.50)
        self.assertAlmostEqual(account.get_balance(), 85.0)

        account.withdraw(85.0)
        self.assertAlmostEqual(account.get_balance(), 0.0)

    def test_invalid_transactions_do_not_mutate_balance(self) -> None:
        """Verify invalid transactions raise and leave balance unchanged."""
        account = BankAccount()
        account.deposit(50.0)

        for bad_val in [0, -10, float("nan"), float("inf"), float("-inf")]:
            with self.assertRaises(ValueError):
                account.deposit(bad_val)
            self.assertAlmostEqual(account.get_balance(), 50.0)

            with self.assertRaises(ValueError):
                account.withdraw(bad_val)
            self.assertAlmostEqual(account.get_balance(), 50.0)

        with self.assertRaises(ValueError):
            account.withdraw(50.01)
        self.assertAlmostEqual(account.get_balance(), 50.0)

        for bad_type in [True, False, "25", None]:
            with self.assertRaises(TypeError):
                account.deposit(bad_type)  # type: ignore[arg-type]
            self.assertAlmostEqual(account.get_balance(), 50.0)

            with self.assertRaises(TypeError):
                account.withdraw(bad_type)  # type: ignore[arg-type]
            self.assertAlmostEqual(account.get_balance(), 50.0)


if __name__ == "__main__":
    unittest.main()
