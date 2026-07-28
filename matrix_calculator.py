#!/usr/bin/env python3
"""
Matrix Calculator Module
Perform matrix operations: addition, subtraction, multiplication,
transpose, determinant, inverse, rank, eigenvalues approximation,
and beautiful matrix display.
"""

import math
from typing import List, Optional, Tuple


class MatrixError(Exception):
    """Custom exception for matrix operations."""
    pass


class Matrix:
    """A matrix class with full arithmetic and linear algebra support."""

    def __init__(self, data: List[List[float]]):
        if not data or not data[0]:
            raise MatrixError("Matrix cannot be empty")
        self.rows = len(data)
        self.cols = len(data[0])
        if any(len(row) != self.cols for row in data):
            raise MatrixError("All rows must have the same number of columns")
        self.data = [row[:] for row in data]

    @classmethod
    def zeros(cls, rows: int, cols: int) -> 'Matrix':
        """Create a zero matrix."""
        return cls([[0.0] * cols for _ in range(rows)])

    @classmethod
    def identity(cls, n: int) -> 'Matrix':
        """Create an identity matrix."""
        m = cls.zeros(n, n)
        for i in range(n):
            m.data[i][i] = 1.0
        return m

    @classmethod
    def from_string(cls, s: str) -> 'Matrix':
        """Parse a matrix from string like '1,2,3;4,5,6'."""
        rows = s.strip().split(';')
        data = []
        for row in rows:
            data.append([float(x.strip()) for x in row.split(',')])
        return cls(data)

    # ─── Display ─────────────────────────────────────────────

    def __repr__(self):
        return f"Matrix({self.rows}x{self.cols})"

    def display(self, title: str = "") -> str:
        """Pretty-print the matrix with alignment."""
        str_nums = []
        for row in self.data:
            str_row = []
            for val in row:
                if val == int(val):
                    str_row.append(str(int(val)))
                elif abs(val) < 1e-10:
                    str_row.append("  0  ")
                else:
                    str_row.append(f"{val:>7.4f}")
            str_nums.append(str_row)

        col_widths = [0] * self.cols
        for row in str_nums:
            for j, cell in enumerate(row):
                col_widths[j] = max(col_widths[j], len(cell))

        lines = []
        if title:
            lines.append(f"  {title}")
        top = "    " + "  ".join("" for _ in range(self.cols))
        lines.append(f"    {'  '.join('┌' + '─' * (w + 2) + '┐' for w in col_widths)}")
        for row in str_nums:
            mid = "  ".join(f"│ {cell:>{col_widths[j]}} " for j, cell in enumerate(row))
            lines.append(f"  {mid} │")
        lines.append(f"    {'  '.join('└' + '─' * (w + 2) + '┘' for w in col_widths)}")
        return "\n".join(lines)

    # ─── Element Access ──────────────────────────────────────

    def __getitem__(self, key):
        if isinstance(key, tuple):
            return self.data[key[0]][key[1]]
        return self.data[key]

    def __setitem__(self, key, value):
        if isinstance(key, tuple):
            self.data[key[0]][key[1]] = value
        else:
            self.data[key] = value

    def __eq__(self, other):
        if not isinstance(other, Matrix):
            return False
        return self.data == other.data

    # ─── Arithmetic Operations ───────────────────────────────

    def __add__(self, other):
        if self.rows != other.rows or self.cols != other.cols:
            raise MatrixError(f"Cannot add {self.rows}x{self.cols} and {other.rows}x{other.cols}")
        return Matrix([[self.data[i][j] + other.data[i][j] for j in range(self.cols)] for i in range(self.rows)])

    def __sub__(self, other):
        if self.rows != other.rows or self.cols != other.cols:
            raise MatrixError(f"Cannot subtract {self.rows}x{self.cols} and {other.rows}x{other.cols}")
        return Matrix([[self.data[i][j] - other.data[i][j] for j in range(self.cols)] for i in range(self.rows)])

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Matrix([[self.data[i][j] * other for j in range(self.cols)] for i in range(self.rows)])
        if isinstance(other, Matrix):
            if self.cols != other.rows:
                raise MatrixError(f"Cannot multiply {self.rows}x{self.cols} by {other.rows}x{other.cols}")
            result = Matrix.zeros(self.rows, other.cols)
            for i in range(self.rows):
                for j in range(other.cols):
                    result.data[i][j] = sum(self.data[i][k] * other.data[k][j] for k in range(self.cols))
            return result
        return NotImplemented

    def __rmul__(self, other):
        if isinstance(other, (int, float)):
            return self.__mul__(other)
        return NotImplemented

    def __neg__(self):
        return Matrix([[-v for v in row] for row in self.data])

    # ─── Matrix Operations ───────────────────────────────────

    def transpose(self) -> 'Matrix':
        """Return the transpose of this matrix."""
        return Matrix([[self.data[j][i] for j in range(self.rows)] for i in range(self.cols)])

    def determinant(self) -> float:
        """Calculate determinant using cofactor expansion."""
        if self.rows != self.cols:
            raise MatrixError("Determinant only defined for square matrices")
        n = self.rows
        if n == 1:
            return self.data[0][0]
        if n == 2:
            return self.data[0][0] * self.data[1][1] - self.data[0][1] * self.data[1][0]
        det = 0.0
        for j in range(n):
            minor = self._minor(0, j)
            det += ((-1) ** j) * self.data[0][j] * minor.determinant()
        return det

    def _minor(self, row: int, col: int) -> 'Matrix':
        """Get the minor matrix by removing a row and column."""
        new_data = [self.data[i][:col] + self.data[i][col+1:] for i in range(self.rows) if i != row]
        return Matrix(new_data)

    def cofactor(self) -> 'Matrix':
        """Return the cofactor matrix."""
        if self.rows != self.cols:
            raise MatrixError("Cofactor only defined for square matrices")
        n = self.rows
        cof = Matrix.zeros(n, n)
        for i in range(n):
            for j in range(n):
                cof.data[i][j] = ((-1) ** (i + j)) * self._minor(i, j).determinant()
        return cof

    def adjugate(self) -> 'Matrix':
        """Return the adjugate (adjoint) matrix."""
        return self.cofactor().transpose()

    def inverse(self) -> 'Matrix':
        """Calculate the inverse of the matrix."""
        det = self.determinant()
        if abs(det) < 1e-12:
            raise MatrixError("Matrix is singular (determinant = 0), inverse does not exist")
        adj = self.adjugate()
        return adj * (1.0 / det)

    def trace(self) -> float:
        """Return the trace (sum of diagonal elements)."""
        if self.rows != self.cols:
            raise MatrixError("Trace only defined for square matrices")
        return sum(self.data[i][i] for i in range(self.rows))

    def rank(self) -> int:
        """Calculate matrix rank using Gaussian elimination."""
        m = [row[:] for row in self.data]
        r = 0
        for col in range(self.cols):
            pivot = None
            for row in range(r, self.rows):
                if abs(m[row][col]) > 1e-10:
                    pivot = row
                    break
            if pivot is None:
                continue
            m[r], m[pivot] = m[pivot], m[r]
            scale = m[r][col]
            for j in range(self.cols):
                m[r][j] /= scale
            for row in range(self.rows):
                if row != r and abs(m[row][col]) > 1e-10:
                    factor = m[row][col]
                    for j in range(self.cols):
                        m[row][j] -= factor * m[r][j]
            r += 1
        return r

    def is_square(self) -> bool:
        return self.rows == self.cols

    def is_symmetric(self) -> bool:
        if not self.is_square():
            return False
        for i in range(self.rows):
            for j in range(i + 1, self.cols):
                if self.data[i][j] != self.data[j][i]:
                    return False
        return True

    def frobenius_norm(self) -> float:
        """Calculate Frobenius norm."""
        return math.sqrt(sum(v ** 2 for row in self.data for v in row))

    def solve(self, b: 'Matrix') -> 'Matrix':
        """Solve Ax = b using Gaussian elimination with partial pivoting."""
        if self.rows != self.cols:
            raise MatrixError("Coefficient matrix must be square")
        if b.rows != self.rows or b.cols != 1:
            raise MatrixError("b must be a column vector matching matrix rows")
        n = self.rows
        aug = [self.data[i][:] + [b.data[i][0]] for i in range(n)]
        for col in range(n):
            max_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
            aug[col], aug[max_row] = aug[max_row], aug[col]
            if abs(aug[col][col]) < 1e-12:
                raise MatrixError("System is singular or nearly singular")
            for j in range(col + 1, n):
                factor = aug[j][col] / aug[col][col]
                for k in range(col, n + 1):
                    aug[j][k] -= factor * aug[col][k]
        x = [0.0] * n
        for i in range(n - 1, -1, -1):
            x[i] = (aug[i][n] - sum(aug[i][j] * x[j] for j in range(i + 1, n))) / aug[i][i]
        return Matrix([[xi] for xi in x])


def demo():
    """Demo of matrix calculator features."""
    print("=" * 60)
    print("  MATRIX CALCULATOR DEMO")
    print("=" * 60)

    A = Matrix([[1, 2, 3], [4, 5, 6], [7, 8, 10]])
    B = Matrix([[2, 0, 1], [3, 1, 2], [0, 2, 1]])

    print(A.display("Matrix A"))
    print()
    print(B.display("Matrix B"))

    print("\n--- Addition (A + B) ---")
    print((A + B).display())

    print("\n--- Multiplication (A * B) ---")
    print((A * B).display())

    print("\n--- Transpose of A ---")
    print(A.transpose().display())

    print(f"\n--- Determinant of A: {A.determinant():.4f} ---")
    print(f"--- Trace of A: {A.trace():.4f} ---")
    print(f"--- Rank of A: {A.rank()} ---")
    print(f"--- Is Symmetric: {A.is_symmetric()} ---")
    print(f"--- Frobenius Norm of A: {A.frobenius_norm():.4f} ---")

    print("\n--- Inverse of A ---")
    A_inv = A.inverse()
    print(A_inv.display())

    print("\n--- Verify: A * A_inv = Identity ---")
    product = A * A_inv
    print(product.display())

    print("\n--- Solve Ax = b where b = [6, 15, 25] ---")
    b = Matrix([[6], [15], [25]])
    x = A.solve(b)
    print(x.display("Solution x"))

    print("\n--- 3x3 Identity Matrix ---")
    print(Matrix.identity(3).display("I(3)"))

    print("\n--- Scalar Multiplication: 2 * A ---")
    print((2 * A).display())

    print("\n--- Parse from string: '1,2;3,4;5,6' ---")
    M = Matrix.from_string("1,2;3,4;5,6")
    print(M.display())


if __name__ == "__main__":
    demo()
