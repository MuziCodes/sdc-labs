"""Lab 8 Task 2: SparseMatrix ADT reusing temu-clone's SparseMatrix (COO/CSR).

Explicit ADT operation classification:
- Creator: ``__init__`` constructs a new ``SparseMatrix`` instance.
- Mutator: ``set`` updates or removes an entry at ``(row, column)``.
- Observers: ``rows``, ``columns``, ``cols``, ``get``, ``non_zero_count``,
  ``density``, ``to_dense``, ``to_coo``, ``to_csr``.
- Producers: ``transpose``, ``add`` return a new ``SparseMatrix`` instance.
"""

from __future__ import annotations

import math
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


def _validate_dimension(value: int, label: str) -> int:
    """Validate that a matrix dimension is a positive integer."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{label} must be an integer.")
    if value <= 0:
        raise ValueError(f"{label} must be greater than zero.")
    return value


def _validate_coords(
    row: int, column: int, max_rows: int, max_cols: int
) -> None:
    """Validate that row and column are in-bounds non-boolean integers."""
    if isinstance(row, bool) or not isinstance(row, int):
        raise TypeError("row index must be an integer.")
    if isinstance(column, bool) or not isinstance(column, int):
        raise TypeError("column index must be an integer.")
    if not (0 <= row < max_rows and 0 <= column < max_cols):
        raise IndexError(
            f"Coordinates ({row}, {column}) out of bounds for "
            f"{max_rows}x{max_cols} SparseMatrix."
        )


def _validate_value(value: float) -> float:
    """Validate that matrix entry value is a finite real number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value must be a real number.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError("value must be finite (not NaN or Inf).")
    return numeric


class SparseMatrix(_BaseSparseMatrix):
    """Lab 8 SparseMatrix ADT wrapping temu-clone's COO/CSR SparseMatrix.

    Operations:
    - Creator: ``__init__``
    - Mutator: ``set``
    - Observers: ``rows``, ``columns``, ``cols``, ``get``, ``non_zero_count``,
      ``density``, ``to_dense``, ``to_coo``, ``to_csr``
    - Producers: ``transpose``, ``add``
    """

    def __init__(self, rows: int, columns: int) -> None:
        """Creator: initialize a ``rows x columns`` sparse matrix."""
        valid_rows = _validate_dimension(rows, "rows")
        valid_cols = _validate_dimension(columns, "columns")
        super().__init__(valid_rows, valid_cols)

    @property
    def columns(self) -> int:
        """Observer: return number of columns."""
        return self.cols

    # pylint: disable=arguments-renamed
    def set(
        self, row: int, column: int, value: float
    ) -> None:  # type: ignore[override]
        """Mutator: set entry at ``(row, column)``; remove if zero."""
        _validate_coords(row, column, self._rows, self._cols)
        numeric = _validate_value(value)
        super().set(row, column, numeric)

    def get(
        self, row: int, column: int
    ) -> float:  # type: ignore[override]
        """Observer: return stored value at ``(row, column)`` or ``0.0``."""
        _validate_coords(row, column, self._rows, self._cols)
        return super().get(row, column)

    # pylint: enable=arguments-renamed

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
        if not isinstance(other, _BaseSparseMatrix):
            raise TypeError("other must be a SparseMatrix instance.")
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
