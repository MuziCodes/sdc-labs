"""Lab 7 Task 3 (Part 2): Process creation with multiprocessing.Process."""

from __future__ import annotations

import multiprocessing
import string
import time


def print_numbers() -> None:
    """Print numbers 1 through 10 from Process 1."""
    for number in range(1, 11):
        print(f"[Process-1 Numbers] {number}", flush=True)
        time.sleep(0.01)


def print_letters() -> None:
    """Print uppercase letters A through Z from Process 2."""
    for letter in string.ascii_uppercase:
        print(f"[Process-2 Letters] {letter}", flush=True)
        time.sleep(0.01)


def main() -> None:
    """Spawn and join the number-printing and letter-printing processes."""
    proc_numbers = multiprocessing.Process(
        target=print_numbers,
        name="Process-Numbers",
    )
    proc_letters = multiprocessing.Process(
        target=print_letters,
        name="Process-Letters",
    )

    proc_numbers.start()
    proc_letters.start()

    proc_numbers.join()
    proc_letters.join()
    print("Both processes finished.")


if __name__ == "__main__":
    main()
