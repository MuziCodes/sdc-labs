"""Lab 7 Task 1: Two threads printing messages simultaneously."""

from __future__ import annotations

import threading
import time


def print_messages(label: str, count: int = 5, delay: float = 0.01) -> None:
    """Print ``Hello from <label>`` ``count`` times with a short pause."""
    for idx in range(1, count + 1):
        print(f"Hello from {label} ({idx}/{count})", flush=True)
        time.sleep(delay)


def main() -> None:
    """Create, start, and join Thread A and Thread B."""
    thread_a = threading.Thread(
        target=print_messages,
        args=("A", 5, 0.01),
        name="Thread-A",
    )
    thread_b = threading.Thread(
        target=print_messages,
        args=("B", 5, 0.01),
        name="Thread-B",
    )

    thread_a.start()
    thread_b.start()

    thread_a.join()
    thread_b.join()
    print("Both threads finished.")


if __name__ == "__main__":
    main()
