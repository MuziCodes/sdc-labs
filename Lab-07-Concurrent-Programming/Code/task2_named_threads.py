"""Lab 7 Task 2: Named threads Reader, Writer, and Logger."""

from __future__ import annotations

from pathlib import Path
import tempfile
import threading
import time


def writer_task(file_path: Path, write_done: threading.Event) -> None:
    """Write numbered sample lines to ``file_path`` and signal completion."""
    thread_name = threading.current_thread().name
    lines = [
        "First line written by Writer",
        "Second line written by Writer",
        "Third line written by Writer",
    ]
    with file_path.open("w", encoding="utf-8") as handle:
        for line_no, text in enumerate(lines, start=1):
            handle.write(f"{text}\n")
            print(
                f"[{thread_name}] Line {line_no}: wrote '{text}'",
                flush=True,
            )
            time.sleep(0.01)
    write_done.set()


def reader_task(file_path: Path, write_done: threading.Event) -> None:
    """Wait for Writer to finish, then read and print numbered lines."""
    thread_name = threading.current_thread().name
    write_done.wait(timeout=5.0)
    with file_path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            print(
                f"[{thread_name}] Line {line_no}: {line.strip()}",
                flush=True,
            )
            time.sleep(0.01)


def logger_task(count: int = 3) -> None:
    """Emit numbered log messages tagged with the thread's name."""
    thread_name = threading.current_thread().name
    for line_no in range(1, count + 1):
        print(
            f"[{thread_name}] Line {line_no}: system heartbeat OK",
            flush=True,
        )
        time.sleep(0.01)


def main() -> None:
    """Run Reader, Writer, and Logger threads using an isolated temp dir."""
    write_done = threading.Event()
    with tempfile.TemporaryDirectory() as tmp_dir:
        target_file = Path(tmp_dir) / "shared_notes.txt"
        writer = threading.Thread(
            target=writer_task,
            args=(target_file, write_done),
            name="Writer",
        )
        reader = threading.Thread(
            target=reader_task,
            args=(target_file, write_done),
            name="Reader",
        )
        logger = threading.Thread(
            target=logger_task,
            args=(3,),
            name="Logger",
        )

        reader.start()
        writer.start()
        logger.start()

        writer.join()
        reader.join()
        logger.join()
    print("All named threads completed; temporary directory cleaned up.")


if __name__ == "__main__":
    main()
