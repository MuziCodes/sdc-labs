"""Lab 9 Task 1: Unit tests for temperature converter."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

_LAB9_DIR = str(Path(__file__).resolve().parent)
if _LAB9_DIR not in sys.path:
    sys.path.insert(0, _LAB9_DIR)

# pylint: disable=wrong-import-position
from task1_temperature_converter import (  # noqa: E402
    to_celsius,
    to_fahrenheit,
)


class TestTemperatureConverter(unittest.TestCase):
    """TDD suite for to_celsius and to_fahrenheit."""

    def test_standard_conversions(self) -> None:
        """Verify standard Fahrenheit-Celsius conversion pairs."""
        self.assertAlmostEqual(to_celsius(32), 0.0)
        self.assertAlmostEqual(to_celsius(212), 100.0)
        self.assertAlmostEqual(to_celsius(-40), -40.0)
        self.assertAlmostEqual(to_celsius(98.6), 37.0)

        self.assertAlmostEqual(to_fahrenheit(0), 32.0)
        self.assertAlmostEqual(to_fahrenheit(100), 212.0)
        self.assertAlmostEqual(to_fahrenheit(-40), -40.0)
        self.assertAlmostEqual(to_fahrenheit(37.0), 98.6)

    def test_absolute_zero_boundaries(self) -> None:
        """Verify absolute zero acceptance and below-zero ValueError."""
        self.assertAlmostEqual(to_celsius(-459.67), -273.15, places=6)
        self.assertAlmostEqual(to_fahrenheit(-273.15), -459.67, places=6)

        with self.assertRaises(ValueError):
            to_celsius(-459.68)
        with self.assertRaises(ValueError):
            to_fahrenheit(-273.16)

    def test_non_finite_and_invalid_types(self) -> None:
        """Verify NaN, Inf, bool, and non-numeric rejections."""
        for bad_val in [float("nan"), float("inf"), float("-inf")]:
            with self.assertRaises(ValueError):
                to_celsius(bad_val)
            with self.assertRaises(ValueError):
                to_fahrenheit(bad_val)

        for bad_type in [True, False, "32", None]:
            with self.assertRaises(TypeError):
                to_celsius(bad_type)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                to_fahrenheit(bad_type)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
