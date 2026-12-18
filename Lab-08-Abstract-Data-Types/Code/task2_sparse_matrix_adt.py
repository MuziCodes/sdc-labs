"""Lab 8 Task 2: SparseMatrix ADT reusing temu-clone's SparseMatrix (COO/CSR).

Explicit ADT operation classification:
- Creator: ``__init__`` constructs a new ``SparseMatrix`` instance.
- Mutator: ``set`` updates or removes an entry at ``(row, column)``.
- Observers: ``rows``, ``columns``, ``cols``, ``get``, ``non_zero_count``,
  ``density``, ``to_dense``, ``to_coo``, ``to_csr``.
- Producers: ``transpose``, ``add`` return a new ``SparseMatrix`` instance.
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
from backend.adt.sparse_matrix_adt import (  # noqa: E402
    SparseMatrix as _BaseSparseMatrix,
)


class SparseMatrix(_BaseSparseMatrix):
    """Lab 8 SparseMatrix ADT wrapping temu-clone's COO/CSR SparseMatrix.

    Operations:
    - Creator: ``__init__``
    - Mutator: ``set``
    - Observers: ``rows``, ``columns``, ``cols``, ``get``, ``non_zero_count``,
      ``density``, ``to_dense``, ``to_coo``, ``to_csr``
    - Producers: ``transpose``, ``add``
    """

    # pylint: disable=useless-parent-delegation
    def __init__(self, rows: int, columns: int) -> None:
        """Creator: initialize a ``rows x columns`` sparse matrix."""
        super().__init__(rows, columns)

    @property
    def columns(self) -> int:
        """Observer: return number of columns."""
        return self.cols

    # pylint: disable=arguments-renamed,useless-parent-delegation
    def set(
        self, row: int, column: int, value: float
    ) -> None:  # type: ignore[override]
        """Mutator: set entry at ``(row, column)``; remove if zero."""
        super().set(row, column, value)

    def get(
        self, row: int, column: int
    ) -> float:  # type: ignore[override]
        """Observer: return stored value at ``(row, column)`` or ``0.0``."""
        return super().get(row, column)

    # pylint: enable=arguments-renamed,useless-parent-delegation

    @classmethod
    def _from_base(cls, base_matrix: _BaseSparseMatrix) -> SparseMatrix:
        """Creator helper: wrap a base SparseMatrix in Lab 8 SparseMatrix."""
        wrapped = cls(base_matrix.rows, base_matrix.cols)
        rows, cols, vals = base_matrix.to_coo()
        for r_idx, c_idx, val in zip(rows, cols, vals):
            wrapped.set(r_idx, c_idx, val)
        return wrapped

    def transpose(self) -> SparseMatrix:
        """Producer: return a transposed ``columns x rows`` SparseMatrix."""
        return self._from_base(super().transpose())

    def add(self, other: _BaseSparseMatrix) -> SparseMatrix:
        """Producer: return a new SparseMatrix equal to ``self + other``."""
        return self._from_base(super().add(other))


def main() -> None:
    """Demonstrate SparseMatrix operations, COO/CSR export, and chaining."""
    mat_a = SparseMatrix(3, 3)
    mat_a.set(0, 1, 5.0)
    mat_a.set(row=2, column=0, value=3.5)

    mat_b = SparseMatrix(3, 3)
    mat_b.set(0, 1, 2.5)
    mat_b.set(1, 2, 4.0)

    print("Sparse A non-zero count:", mat_a.non_zero_count())
    print("Sparse A COO:", mat_a.to_coo())
    print("Sparse A CSR:", mat_a.to_csr())
    print("Sparse A dense:", mat_a.to_dense())

    summed = mat_a.add(mat_b)
    transposed = summed.transpose()
    print("Transposed (A + B) at (1, 0):", transposed.get(row=1, column=0))
    print("Transposed (A + B) dense:", transposed.to_dense())


if __name__ == "__main__":
    main()
