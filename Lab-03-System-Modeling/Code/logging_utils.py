"""EventLogger - the ``isharalink.log`` file from the Maintenance & Support section."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Callable, Optional, Union

from .config import DATETIME_FORMAT


class EventLogger:
    """Writes one line per event: camera disconnects, dropped network frames,
    unknown token look-ups, poor-lighting prompts.

    Parameter -> Datatype | Format | Example
        log_path -> Optional[Path|str] | file path; None = memory only | "logs/isharalink.log"
        echo     -> bool               | True also prints each line     | False
        clock    -> Callable[[], datetime] | returns "now"; injectable for tests | datetime.now
        max_memory_lines -> int        | cap on in-memory history (memory clean-up) | 1000

    Line format:  ``YYYY-MM-DD HH:MM:SS | LEVEL   | COMPONENT | message``
    """

    LEVELS = ("INFO", "WARNING", "ERROR")

    def __init__(self, log_path: Optional[Union[Path, str]] = None, echo: bool = False,
                 clock: Callable[[], datetime] = datetime.now, max_memory_lines: int = 1000) -> None:
        self.log_path = Path(log_path) if log_path else None
        self.echo = echo
        self._clock = clock
        self.max_memory_lines = max_memory_lines
        self.lines: list[str] = []
        if self.log_path:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, level: str, component: str, message: str) -> str:
        """Format one event, append it to memory and (if configured) to the file.

        Parameters
            level     -> str | one of INFO / WARNING / ERROR  | "WARNING"
            component -> str | short upper-case module tag    | "CAMERA"
            message   -> str | one line of free text          | "Poor Lighting Detected (brightness 41)"
        Returns
            str -> the formatted line, e.g.
                   '2026-10-06 14:32:05 | WARNING | CAMERA   | Poor Lighting Detected (brightness 41)'

        >>> from datetime import datetime
        >>> lg = EventLogger(clock=lambda: datetime(2026, 10, 6, 14, 32, 5))
        >>> lg.log("WARNING", "CAMERA", "Poor Lighting Detected (brightness 41)")
        '2026-10-06 14:32:05 | WARNING | CAMERA   | Poor Lighting Detected (brightness 41)'
        """
        level = level.upper()
        if level not in self.LEVELS:
            raise ValueError(f"level must be one of {self.LEVELS}, got {level!r}")
        line = f"{self._clock().strftime(DATETIME_FORMAT)} | {level:<7} | {component.upper():<8} | {message}"
        self.lines.append(line)
        if len(self.lines) > self.max_memory_lines:      # periodic memory clean-up
            del self.lines[: len(self.lines) - self.max_memory_lines]
        if self.log_path:
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        if self.echo:
            print(line)
        return line

    def info(self, component: str, message: str) -> str:
        """Shortcut for ``log("INFO", ...)``.  Returns the formatted line (str)."""
        return self.log("INFO", component, message)

    def warning(self, component: str, message: str) -> str:
        """Shortcut for ``log("WARNING", ...)``.  Returns the formatted line (str)."""
        return self.log("WARNING", component, message)

    def error(self, component: str, message: str) -> str:
        """Shortcut for ``log("ERROR", ...)``.  Returns the formatted line (str)."""
        return self.log("ERROR", component, message)

    def unknown_token(self, token: str) -> str:
        """Record a word that has no sign clip (Risk 10: log unknown tokens).

        Parameters
            token -> str | lower-case word | "netflix"
        Returns
            str -> '... | WARNING | LOOKUP   | unknown token 'netflix' -> fingerspelling fallback'

        >>> lg = EventLogger()
        >>> lg.unknown_token("netflix").endswith("unknown token 'netflix' -> fingerspelling fallback")
        True
        """
        return self.warning("LOOKUP", f"unknown token '{token}' -> fingerspelling fallback")

    def tail(self, n: int = 10) -> list[str]:
        """Return the last *n* lines held in memory.

        Parameters
            n -> int | >= 1 | 3
        Returns
            list[str] -> e.g. ['2026-10-06 ... | INFO    | APP      | started']

        >>> lg = EventLogger(); _ = lg.info("APP", "a"); _ = lg.info("APP", "b")
        >>> [l.split("| ")[-1] for l in lg.tail(1)]
        ['b']
        """
        return self.lines[-max(1, n):]
