"""Lab 8 Task 3: Undo/Redo Text Editor ADT using two Stack ADTs.

Explicit ADT operation classification:
- Creator: ``__init__`` constructs a new ``TextEditorUndoRedo`` instance.
- Mutators: ``write``, ``delete``, ``undo``, ``redo`` update document and
  stack state.
- Observers: ``get_text``, ``can_undo``, ``can_redo`` inspect current state
  without mutating it.
- Producer: N/A (operations mutate the editor state or observe it).
"""

from __future__ import annotations

import os
from pathlib import Path
import sys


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
from backend.adt.stack_adt import Stack  # noqa: E402


class TextEditorUndoRedo:
    """Simple text editor managing Undo/Redo via two ``Stack`` ADTs.

    Operations:
    - Creator: ``__init__``
    - Mutators: ``write``, ``delete``, ``undo``, ``redo``
    - Observers: ``get_text``, ``can_undo``, ``can_redo``
    """

    def __init__(self) -> None:
        """Creator: initialize an empty document with Undo and Redo stacks."""
        self._document: str = ""
        self._undo_stack: Stack[tuple[str, str]] = Stack()
        self._redo_stack: Stack[tuple[str, str]] = Stack()

    def write(self, text: str) -> None:
        """Mutator: append ``text`` to document; empty string is a no-op."""
        if not isinstance(text, str):
            raise TypeError("text must be a string.")
        if text == "":
            return
        self._document += text
        self._undo_stack.push(("write", text))
        self._redo_stack.clear()

    def delete(self, n_chars: int) -> None:
        """Mutator: delete up to ``n_chars`` trailing characters."""
        if isinstance(n_chars, bool) or not isinstance(n_chars, int):
            raise TypeError("n_chars must be an integer.")
        if n_chars < 0:
            raise ValueError("n_chars must be non-negative.")
        if n_chars == 0 or not self._document:
            return
        actual = min(n_chars, len(self._document))
        deleted = self._document[-actual:]
        self._document = self._document[:-actual]
        self._undo_stack.push(("delete", deleted))
        self._redo_stack.clear()

    def undo(self) -> bool:
        """Mutator: revert the most recent edit; return False if empty."""
        if self._undo_stack.is_empty():
            return False
        op, payload = self._undo_stack.pop()
        if op == "write":
            self._document = self._document[: -len(payload)]
        else:
            self._document += payload
        self._redo_stack.push((op, payload))
        return True

    def redo(self) -> bool:
        """Mutator: re-apply the most recently undone edit."""
        if self._redo_stack.is_empty():
            return False
        op, payload = self._redo_stack.pop()
        if op == "write":
            self._document += payload
        else:
            self._document = self._document[: -len(payload)]
        self._undo_stack.push((op, payload))
        return True

    def get_text(self) -> str:
        """Observer: return the current document text."""
        return self._document

    def can_undo(self) -> bool:
        """Observer: return True if at least one edit can be undone."""
        return not self._undo_stack.is_empty()

    def can_redo(self) -> bool:
        """Observer: return True if at least one edit can be redone."""
        return not self._redo_stack.is_empty()


def main() -> None:
    """Demonstrate write, delete, undo, and redo operations."""
    editor = TextEditorUndoRedo()
    editor.write("Hello")
    editor.write(" World!")
    print("After writes :", repr(editor.get_text()))
    editor.delete(1)
    print("After delete :", repr(editor.get_text()))
    editor.undo()
    print("After undo 1 :", repr(editor.get_text()))
    editor.undo()
    print("After undo 2 :", repr(editor.get_text()))
    editor.redo()
    print("After redo 1 :", repr(editor.get_text()))


if __name__ == "__main__":
    main()
