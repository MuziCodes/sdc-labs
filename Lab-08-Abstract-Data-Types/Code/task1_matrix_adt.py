"""Lab 8 Task 1: Dense Matrix Abstract Data Type (ADT).

Explicit ADT operation classification:
- Creator: ``__init__`` constructs a new ``Matrix`` instance.
- Mutator: ``set`` modifies an element in place.
- Observers: ``rows``, ``columns``, ``get``, ``display``, ``to_list`` inspect
  the matrix without modifying it.
- Producers: ``add``, ``multiply``, ``transpose`` create and return a new
  ``Matrix`` derived from existing ``Matrix`` instances.
"""

from __future__ import annotations

import math


def _validate_dimension(value: int, label: str) -> int:
    """Validate that a matrix dimension is a positive integer."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{label} must be an integer.")
    if value <= 0:
        raise ValueError(f"{label} must be greater than zero.")
    return value


def _validate_number(value: float, label: str = "Value") -> float:
    """Validate that a matrix cell value is a finite real number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must be a real number.")
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"{label} must be finite (not NaN or Inf).")
    return numeric


class Matrix:
    """Dense two-dimensional numeric Matrix ADT.

    Operations:
    - Creator: ``__init__``
    - Mutator: ``set``
    - Observers: ``rows``, ``columns``, ``get``, ``display``, ``to_list``
    - Producers: ``add``, ``multiply``, ``transpose``
    """

    def __init__(
        self,
        rows: int,
        columns: int,
        fill_value: float = 0,
    ) -> None:
        """Creator: construct a ``rows x columns`` matrix filled with value."""
        valid_rows = _validate_dimension(rows, "rows")
        valid_columns = _validate_dimension(columns, "columns")
        valid_fill = _validate_number(fill_value, "fill_value")
        self._rows = valid_rows
        self._columns = valid_columns
        self._data: list[list[float]] = [
            [valid_fill for _ in range(valid_columns)]
            for _ in range(valid_rows)
        ]

    @property
    def rows(self) -> int:
        """Observer: return number of rows."""
        return self._rows

    @property
    def columns(self) -> int:
        """Observer: return number of columns."""
        return self._columns

    def _validate_indices(self, row: int, column: int) -> None:
        """Observer helper: enforce explicit non-negative bounds."""
        if isinstance(row, bool) or not isinstance(row, int):
            raise TypeError("row index must be an integer.")
        if isinstance(column, bool) or not isinstance(column, int):
            raise TypeError("column index must be an integer.")
        if not (0 <= row < self._rows and 0 <= column < self._columns):
            raise IndexError(
                f"Index ({row}, {column}) out of bounds for "
                f"{self._rows}x{self._columns} Matrix."
            )

    def get(self, row: int, column: int) -> float:
        """Observer: return the element at ``(row, column)``."""
        self._validate_indices(row, column)
        return self._data[row][column]

    def set(self, row: int, column: int, value: float) -> None:
        """Mutator: assign ``value`` at ``(row, column)`` in place."""
        self._validate_indices(row, column)
        self._data[row][column] = _validate_number(value, "value")

    def add(self, other: Matrix) -> Matrix:
        """Producer: return a new Matrix equal to ``self + other``."""
        if not isinstance(other, Matrix):
            raise TypeError("other must be a Matrix instance.")
        if self._rows != other.rows or self._columns != other.columns:
            raise ValueError(
                "Matrix dimensions must match for addition: "
                f"{self._rows}x{self._columns} vs "
                f"{other.rows}x{other.columns}."
            )
        result = Matrix(self._rows, self._columns)
        for r_idx in range(self._rows):
            for c_idx in range(self._columns):
                result.set(
                    r_idx,
                    c_idx,
                    self._data[r_idx][c_idx] + other.get(r_idx, c_idx),
                )
        return result

    def multiply(self, other: Matrix) -> Matrix:
        """Producer: return a new Matrix equal to ``self @ other``."""
        if not isinstance(other, Matrix):
            raise TypeError("other must be a Matrix instance.")
        if self._columns != other.rows:
            raise ValueError(
                "Inner dimensions must match for multiplication: "
                f"{self._rows}x{self._columns} vs "
                f"{other.rows}x{other.columns}."
            )
        result = Matrix(self._rows, other.columns)
        for r_idx in range(self._rows):
            for c_idx in range(other.columns):
                dot = sum(
                    self._data[r_idx][k] * other.get(k, c_idx)
                    for k in range(self._columns)
                )
                result.set(r_idx, c_idx, dot)
        return result

    def transpose(self) -> Matrix:
        """Producer: return a new transposed ``columns x rows`` Matrix."""
        result = Matrix(self._columns, self._rows)
        for r_idx in range(self._rows):
            for c_idx in range(self._columns):
                result.set(c_idx, r_idx, self._data[r_idx][c_idx])
        return result

    def to_list(self) -> list[list[float]]:
        """Observer: return a deep copy of matrix rows as lists."""
        return [list(row) for row in self._data]

    def display(self) -> None:
        """Observer: print a formatted grid representation of the matrix."""
        for row in self._data:
            formatted = "  ".join(f"{val:8.2f}" for val in row)
            print(f"[ {formatted} ]")


def main() -> None:
    """Demonstrate Matrix ADT Creator, Mutator, Producer, and Observers."""
    mat_a = Matrix(2, 2)
    mat_a.set(0, 0, 1)
    mat_a.set(0, 1, 2)
    mat_a.set(1, 0, 3)
    mat_a.set(1, 1, 4)

    mat_b = Matrix(2, 2, fill_value=5)
    print("Matrix A:")
    mat_a.display()
    print("Matrix B:")
    mat_b.display()
    print("A + B:")
    mat_a.add(mat_b).display()
    print("A * B:")
    mat_a.multiply(mat_b).display()
    print("Transpose(A):")
    mat_a.transpose().display()


if __name__ == "__main__":
    main()
