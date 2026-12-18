"""Lab 9 Task 2: Unit tests for string utilities."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

_LAB9_DIR = str(Path(__file__).resolve().parent)
if _LAB9_DIR not in sys.path:
    sys.path.insert(0, _LAB9_DIR)

# pylint: disable=wrong-import-position
from task2_string_utils import (  # noqa: E402
    count_vowels,
    is_palindrome,
    reverse_string,
)


class TestStringUtils(unittest.TestCase):
    """TDD suite for reverse_string, is_palindrome, and count_vowels."""

    def test_reverse_string(self) -> None:
        """Verify reverse_string on normal, empty, and single-char inputs."""
        self.assertEqual(reverse_string("hello"), "olleh")
        self.assertEqual(reverse_string(""), "")
        self.assertEqual(reverse_string("a"), "a")
        self.assertEqual(reverse_string("Python 3.13"), "31.3 nohtyP")

    def test_is_palindrome(self) -> None:
        """Verify palindrome detection with case and punctuation."""
        self.assertTrue(is_palindrome("Racecar"))
        self.assertTrue(is_palindrome("A man, a plan, a canal: Panama"))
        self.assertTrue(is_palindrome(""))
        self.assertTrue(is_palindrome("x"))
        self.assertTrue(is_palindrome("12321"))
        self.assertFalse(is_palindrome("hello"))
        self.assertFalse(is_palindrome("Software"))

    def test_count_vowels(self) -> None:
        """Verify case-insensitive vowel counting."""
        self.assertEqual(count_vowels("hello"), 2)
        self.assertEqual(count_vowels("AEIOUaeiou"), 10)
        self.assertEqual(count_vowels("rhythm"), 0)
        self.assertEqual(count_vowels(""), 0)

    def test_rejects_non_string_inputs(self) -> None:
        """Verify non-str inputs raise TypeError across all helpers."""
        for bad in [None, 123, ["a"], b"bytes"]:
            with self.assertRaises(TypeError):
                reverse_string(bad)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                is_palindrome(bad)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                count_vowels(bad)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
