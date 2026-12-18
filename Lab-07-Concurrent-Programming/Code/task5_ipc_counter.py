"""Lab 7 Task 5: IPC data sharing with multiprocessing Value and Lock."""

from __future__ import annotations

import multiprocessing
import threading
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from multiprocessing.sharedctypes import Synchronized
    from multiprocessing.synchronize import Lock as MpLock

INCREMENTS_PER_WORKER = 100_000

counter = 0  # pylint: disable=invalid-name


def increment_global() -> None:
    """Increment module-level ``counter`` 100,000 times (baseline)."""
    global counter  # pylint: disable=global-statement
    for _ in range(INCREMENTS_PER_WORKER):
        counter += 1


def increment_shared(
    shared_counter: Synchronized[int],
    lock: MpLock,
    iterations: int = INCREMENTS_PER_WORKER,
) -> None:
    """Increment a shared ``multiprocessing.Value`` safely under a ``Lock``."""
    for _ in range(iterations):
        with lock:
            shared_counter.value += 1


def run_thread_baseline() -> int:
    """Run 2 threads mutating the shared global ``counter``."""
    global counter  # pylint: disable=global-statement
    counter = 0  # pylint: disable=invalid-name
    t1 = threading.Thread(target=increment_global)
    t2 = threading.Thread(target=increment_global)
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    return counter


def run_isolated_process_baseline() -> int:
    """Run 2 processes mutating independent copies of global ``counter``."""
    global counter  # pylint: disable=global-statement
    counter = 0  # pylint: disable=invalid-name
    ctx = multiprocessing.get_context("spawn")
    p1 = ctx.Process(target=increment_global)
    p2 = ctx.Process(target=increment_global)
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    return counter


def run_shared_ipc_counter() -> int:
    """Run 2 processes updating ``Value('i', 0)`` under ``Lock()``."""
    ctx = multiprocessing.get_context("spawn")
    shared_counter = ctx.Value("i", 0)
    lock = ctx.Lock()
    p1 = ctx.Process(
        target=increment_shared,
        args=(shared_counter, lock, INCREMENTS_PER_WORKER),
    )
    p2 = ctx.Process(
        target=increment_shared,
        args=(shared_counter, lock, INCREMENTS_PER_WORKER),
    )
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    return int(shared_counter.value)


def main() -> None:
    """Execute baseline comparison and synchronized IPC shared counter."""
    thread_result = run_thread_baseline()
    isolated_proc_result = run_isolated_process_baseline()
    ipc_proc_result = run_shared_ipc_counter()

    print(f"Baseline Thread counter           : {thread_result}")
    print(f"Baseline Isolated Process counter : {isolated_proc_result}")
    print(f"IPC Shared Value+Lock counter     : {ipc_proc_result}")


if __name__ == "__main__":
    main()
