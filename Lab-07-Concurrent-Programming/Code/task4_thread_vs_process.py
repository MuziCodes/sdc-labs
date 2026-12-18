"""Lab 7 Task 4: Compare CPU-bound execution in 2 threads vs 2 processes."""

from __future__ import annotations

import multiprocessing
import os
from pathlib import Path
import sys
import threading
import time


def _ensure_temu_clone_on_path() -> Path:
    """Resolve and add ``temu-clone`` root to ``sys.path``."""
    env_root = os.environ.get("TEMU_CLONE_ROOT")
    if env_root:
        candidate = Path(env_root).resolve()
        if (candidate / "backend").is_dir():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            return candidate

    for parent in Path(__file__).resolve().parents:
        candidate = parent / "temu-clone"
        if (candidate / "backend").is_dir():
            if str(candidate) not in sys.path:
                sys.path.insert(0, str(candidate))
            return candidate

    raise ImportError("Could not locate temu-clone/backend directory.")


_ensure_temu_clone_on_path()

# pylint: disable=wrong-import-position
from backend.concurrency.analytics_parallel import (  # noqa: E402
    run_thread_vs_process_benchmark,
)


def cpu_bound_loop(limit: int = 5_000_000) -> int:
    """Loop from 1 to ``limit`` without printing inside the loop."""
    total = 0
    for idx in range(1, limit + 1):
        total += idx
    return total


def measure_two_threads(limit: int = 5_000_000) -> float:
    """Run ``cpu_bound_loop`` in 2 threads; return elapsed seconds."""
    start = time.perf_counter()
    threads = [
        threading.Thread(target=cpu_bound_loop, args=(limit,))
        for _ in range(2)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return time.perf_counter() - start


def measure_two_processes(limit: int = 5_000_000) -> float:
    """Run ``cpu_bound_loop`` in 2 processes and return elapsed seconds."""
    start = time.perf_counter()
    processes = [
        multiprocessing.Process(target=cpu_bound_loop, args=(limit,))
        for _ in range(2)
    ]
    for proc in processes:
        proc.start()
    for proc in processes:
        proc.join()
    return time.perf_counter() - start


def main() -> None:
    """Compare standalone 2-thread vs 2-process run and temu-clone run."""
    limit = 5_000_000
    thread_time = measure_two_threads(limit)
    process_time = measure_two_processes(limit)

    print(f"Standalone CPU Loop (1 to {limit:,} x 2 workers):")
    print(f"  2 Threads   : {thread_time:.4f}s")
    print(f"  2 Processes : {process_time:.4f}s")
    faster = "Processes" if process_time < thread_time else "Threads"
    print(f"  Faster      : {faster}")

    print(
        "\ntemu-clone Analytics Parallel Benchmark "
        "(spawn, 5,000,000 iters):"
    )
    benchmark = run_thread_vs_process_benchmark(cpu_iterations=limit)
    for key, value in benchmark.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
