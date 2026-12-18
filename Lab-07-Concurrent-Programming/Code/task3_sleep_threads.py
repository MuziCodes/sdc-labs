"""Lab 7 Task 3 (Part 1): Thread pause frequency using time.sleep()."""

from __future__ import annotations

import threading
import time


def periodic_printer(
    label: str,
    interval: float,
    iterations: int,
    start_time: float,
) -> None:
    """Print ``label`` at ``interval`` second intervals for ``iterations``."""
    for step in range(1, iterations + 1):
        time.sleep(interval)
        elapsed = time.perf_counter() - start_time
        print(
            f"[{elapsed:0.3f}s] Thread {label} tick {step}/{iterations} "
            f"(sleep={interval}s)",
            flush=True,
        )


def main() -> None:
    """Start Thread A (0.1s x 6) and Thread B (0.3s x 3) concurrently."""
    start_time = time.perf_counter()
    thread_a = threading.Thread(
        target=periodic_printer,
        args=("A", 0.1, 6, start_time),
        name="Thread-A",
    )
    thread_b = threading.Thread(
        target=periodic_printer,
        args=("B", 0.3, 3, start_time),
        name="Thread-B",
    )

    thread_a.start()
    thread_b.start()

    thread_a.join()
    thread_b.join()
    print("Completed sleep-interval demonstration.")


if __name__ == "__main__":
    main()
