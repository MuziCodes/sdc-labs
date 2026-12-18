"""Lab 9 Task 2: String utilities module (TDD)."""

from __future__ import annotations

_VOWELS = frozenset("aeiouAEIOU")


def _require_str(value: str, label: str = "s") -> str:
    """Validate that ``value`` is a ``str`` instance."""
    if not isinstance(value, str):
        raise TypeError(f"{label} must be a string.")
    return value


def reverse_string(s: str) -> str:
    """Return the reversed version of ``s``."""
    text = _require_str(s)
    return text[::-1]


def is_palindrome(s: str) -> bool:
    """Return True if alphanumeric characters in ``s`` form a palindrome."""
    text = _require_str(s)
    normalized = [ch.lower() for ch in text if ch.isalnum()]
    return normalized == normalized[::-1]


def count_vowels(s: str) -> int:
    """Return the count of ASCII vowels (a, e, i, o, u) in ``s``."""
    text = _require_str(s)
    return sum(1 for ch in text if ch in _VOWELS)
