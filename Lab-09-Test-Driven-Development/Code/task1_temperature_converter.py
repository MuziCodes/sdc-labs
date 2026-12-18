"""Lab 9 Task 1: Temperature converter module (TDD)."""

from __future__ import annotations

import math

ABSOLUTE_ZERO_CELSIUS = -273.15
ABSOLUTE_ZERO_FAHRENHEIT = -459.67


def _validate_temperature(value: float, label: str) -> float:
    """Validate that ``value`` is a finite real number (not bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must be an int or float.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{label} must be finite (not NaN or Inf).")
    return numeric


def to_celsius(fahrenheit: float) -> float:
    """Convert Fahrenheit temperature to Celsius, enforcing absolute zero."""
    temp_f = _validate_temperature(fahrenheit, "fahrenheit")
    if temp_f < ABSOLUTE_ZERO_FAHRENHEIT:
        raise ValueError(
            "fahrenheit cannot be below absolute zero (-459.67 F)."
        )
    return (temp_f - 32.0) * 5.0 / 9.0


def to_fahrenheit(celsius: float) -> float:
    """Convert Celsius temperature to Fahrenheit, enforcing absolute zero."""
    temp_c = _validate_temperature(celsius, "celsius")
    if temp_c < ABSOLUTE_ZERO_CELSIUS:
        raise ValueError(
            "celsius cannot be below absolute zero (-273.15 C)."
        )
    return (temp_c * 9.0 / 5.0) + 32.0
