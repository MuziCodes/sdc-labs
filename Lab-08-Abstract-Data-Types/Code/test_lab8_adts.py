"""Comprehensive unittest suite for Lab 8 ADTs."""

from __future__ import annotations

import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import unittest

_LAB8_DIR = str(Path(__file__).resolve().parent)
if _LAB8_DIR not in sys.path:
    sys.path.insert(0, _LAB8_DIR)

# pylint: disable=wrong-import-position
from task1_matrix_adt import Matrix  # noqa: E402
from task2_sparse_matrix_adt import SparseMatrix  # noqa: E402
from task3_undo_redo_adt import TextEditorUndoRedo  # noqa: E402


class TestMatrixADT(unittest.TestCase):
    """Tests for dense Matrix ADT (Lab 8 Task 1)."""

    def test_creator_and_dimension_validation(self) -> None:
        """Verify Matrix initialization, dimensions, and fill validation."""
        mat = Matrix(2, 3, fill_value=1.5)
        self.assertEqual(mat.rows, 2)
        self.assertEqual(mat.columns, 3)
        self.assertEqual(mat.get(1, 2), 1.5)

        for bad_rows, bad_cols in [(0, 2), (2, 0), (-1, 3), (3, -2)]:
            with self.assertRaises(ValueError):
                Matrix(bad_rows, bad_cols)

        with self.assertRaises(TypeError):
            Matrix(True, 2)
        with self.assertRaises(ValueError):
            Matrix(2, 2, fill_value=float("nan"))

        for bad_val in [float("inf"), float("-inf"), float("nan")]:
            with self.assertRaises(ValueError):
                mat.set(0, 0, bad_val)

    def test_bounds_block_negative_wraparound(self) -> None:
        """Verify negative and out-of-range indices raise IndexError."""
        mat = Matrix(2, 2)
        mat.set(0, 1, 9)
        self.assertEqual(mat.get(row=0, column=1), 9.0)

        for bad_row, bad_col in [(-1, 0), (0, -1), (2, 0), (0, 2)]:
            with self.assertRaises(IndexError):
                mat.get(bad_row, bad_col)
            with self.assertRaises(IndexError):
                mat.set(bad_row, bad_col, 1)

    def test_add_multiply_transpose_and_display(self) -> None:
        """Verify add, multiply, transpose, and display formatting."""
        mat_a = Matrix(2, 3)
        mat_a.set(0, 0, 1)
        mat_a.set(0, 1, 2)
        mat_a.set(0, 2, 3)
        mat_a.set(1, 0, 4)
        mat_a.set(1, 1, 5)
        mat_a.set(1, 2, 6)

        mat_b = Matrix(2, 3, fill_value=1)
        summed = mat_a.add(mat_b)
        self.assertEqual(summed.get(0, 0), 2.0)
        self.assertEqual(summed.get(1, 2), 7.0)
        self.assertEqual(mat_a.get(0, 0), 1.0)

        with self.assertRaises(ValueError):
            mat_a.add(Matrix(3, 2))

        mat_c = Matrix(3, 2)
        mat_c.set(0, 0, 7)
        mat_c.set(0, 1, 8)
        mat_c.set(1, 0, 9)
        mat_c.set(1, 1, 10)
        mat_c.set(2, 0, 11)
        mat_c.set(2, 1, 12)

        product = mat_a.multiply(mat_c)
        self.assertEqual((product.rows, product.columns), (2, 2))
        self.assertEqual(product.get(0, 0), 58.0)
        self.assertEqual(product.get(0, 1), 64.0)
        self.assertEqual(product.get(1, 0), 139.0)
        self.assertEqual(product.get(1, 1), 154.0)

        with self.assertRaises(ValueError):
            mat_a.multiply(Matrix(2, 2))

        transposed = mat_a.transpose()
        self.assertEqual((transposed.rows, transposed.columns), (3, 2))
        self.assertEqual(transposed.get(2, 1), 6.0)

        buf = io.StringIO()
        with redirect_stdout(buf):
            product.display()
        self.assertIn("58.00", buf.getvalue())


class TestSparseMatrixADT(unittest.TestCase):
    """Tests for SparseMatrix ADT reusing temu-clone COO/CSR."""

    def test_keyword_args_zero_removal_and_formats(self) -> None:
        """Verify keyword args, zero pruning, COO, CSR, and dense exports."""
        sparse = SparseMatrix(3, 4)
        self.assertEqual(sparse.rows, 3)
        self.assertEqual(sparse.columns, 4)
        sparse.set(row=0, column=2, value=5.0)
        sparse.set(row=2, column=1, value=8.0)
        self.assertEqual(sparse.get(row=0, column=2), 5.0)
        self.assertEqual(sparse.get(row=1, column=1), 0.0)
        self.assertEqual(sparse.non_zero_count(), 2)

        sparse.set(row=0, column=2, value=0.0)
        self.assertEqual(sparse.non_zero_count(), 1)
        self.assertEqual(sparse.to_coo(), ([2], [1], [8.0]))
        self.assertEqual(sparse.to_csr(), ([0, 0, 0, 1], [1], [8.0]))
        self.assertEqual(
            sparse.to_dense(),
            [
                [0.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 0.0],
                [0.0, 8.0, 0.0, 0.0],
            ],
        )

    def test_chained_transpose_and_add_preserve_subclass(self) -> None:
        """Verify chained add/transpose preserve Lab 8 SparseMatrix type."""
        mat_a = SparseMatrix(2, 3)
        mat_a.set(row=0, column=1, value=3.0)
        mat_b = SparseMatrix(2, 3)
        mat_b.set(row=0, column=1, value=4.0)
        mat_b.set(row=1, column=2, value=2.0)

        summed = mat_a.add(mat_b)
        self.assertIsInstance(summed, SparseMatrix)
        self.assertEqual(summed.get(row=0, column=1), 7.0)

        transposed = summed.transpose()
        self.assertIsInstance(transposed, SparseMatrix)
        self.assertEqual((transposed.rows, transposed.columns), (3, 2))
        self.assertEqual(transposed.get(row=1, column=0), 7.0)
        self.assertEqual(transposed.get(row=2, column=1), 2.0)

        with self.assertRaises(IndexError):
            transposed.get(row=-1, column=0)
        with self.assertRaises(ValueError):
            mat_a.add(SparseMatrix(3, 2))

    def test_sparse_matrix_boundary_and_type_validation(self) -> None:
        """Verify SparseMatrix rejects bool/float dims, indices, and NaN."""
        for bad_rows, bad_cols in [(True, 2), (2, False), (2.5, 2), (2, 1.5)]:
            with self.assertRaises(TypeError):
                SparseMatrix(bad_rows, bad_cols)  # type: ignore[arg-type]

        for bad_rows, bad_cols in [(0, 2), (2, 0), (-1, 2), (2, -3)]:
            with self.assertRaises(ValueError):
                SparseMatrix(bad_rows, bad_cols)

        mat = SparseMatrix(2, 3)
        for bad_r, bad_c in [(True, 0), (0, False), (1.0, 0), (0, 2.5)]:
            with self.assertRaises(TypeError):
                mat.set(bad_r, bad_c, 1.0)  # type: ignore[arg-type]
            with self.assertRaises(TypeError):
                mat.get(bad_r, bad_c)  # type: ignore[arg-type]

        for bad_r, bad_c in [(-1, 0), (0, -1), (2, 0), (0, 3)]:
            with self.assertRaises(IndexError):
                mat.set(bad_r, bad_c, 1.0)
            with self.assertRaises(IndexError):
                mat.get(bad_r, bad_c)

        for bad_type in [True, "5.0", None]:
            with self.assertRaises(TypeError):
                mat.set(0, 0, bad_type)  # type: ignore[arg-type]

        for non_finite in [float("nan"), float("inf"), float("-inf")]:
            with self.assertRaises(ValueError):
                mat.set(0, 0, non_finite)

        with self.assertRaises(TypeError):
            mat.add("bad")  # type: ignore[arg-type]


class TestTextEditorUndoRedoADT(unittest.TestCase):
    """Tests for dual-stack TextEditorUndoRedo ADT."""

    def test_write_delete_undo_redo_and_redo_clear(self) -> None:
        """Verify write/delete/undo/redo transitions and redo clearing."""
        editor = TextEditorUndoRedo()
        self.assertEqual(editor.get_text(), "")
        self.assertFalse(editor.undo())
        self.assertFalse(editor.redo())

        editor.write("")
        self.assertFalse(editor.can_undo())

        editor.write("Hello")
        editor.write(" World")
        self.assertEqual(editor.get_text(), "Hello World")

        editor.delete(0)
        self.assertEqual(editor.get_text(), "Hello World")

        editor.delete(6)
        self.assertEqual(editor.get_text(), "Hello")

        self.assertTrue(editor.undo())
        self.assertEqual(editor.get_text(), "Hello World")
        self.assertTrue(editor.undo())
        self.assertEqual(editor.get_text(), "Hello")
        self.assertTrue(editor.redo())
        self.assertEqual(editor.get_text(), "Hello World")

        editor.write("!")
        self.assertFalse(editor.can_redo())
        self.assertFalse(editor.redo())
        self.assertEqual(editor.get_text(), "Hello World!")

    def test_delete_clamping_and_validation(self) -> None:
        """Verify delete clamping on empty/short docs and type checks."""
        editor = TextEditorUndoRedo()
        editor.delete(5)
        self.assertFalse(editor.can_undo())

        editor.write("abc")
        editor.delete(99)
        self.assertEqual(editor.get_text(), "")
        self.assertTrue(editor.undo())
        self.assertEqual(editor.get_text(), "abc")

        with self.assertRaises(TypeError):
            editor.write(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            editor.delete(True)
        with self.assertRaises(TypeError):
            editor.delete("2")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            editor.delete(-1)


if __name__ == "__main__":
    unittest.main()
