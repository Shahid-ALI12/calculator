#!/usr/bin/env python3
"""
Equation Solver Module
Solve linear, quadratic, cubic equations, and systems of linear equations.
Includes beautiful formatted output and step-by-step solutions.
"""

import math
import cmath
from typing import List, Tuple, Optional, Union
from decimal import Decimal, getcontext

getcontext().prec = 50

Number = Union[int, float, complex]


def solve_linear(a: float, b: float) -> Optional[float]:
    """Solve ax + b = 0"""
    if a == 0:
        return None if b != 0 else float('inf')
    return -b / a


def solve_quadratic(a: float, b: float, c: float) -> dict:
    """Solve ax^2 + bx + c = 0. Returns dict with roots and discriminant."""
    if a == 0:
        root = solve_linear(b, c)
        if root is None:
            return {"type": "no_solution", "message": "No solution"}
        return {"type": "linear", "roots": [root], "discriminant": None}

    disc = b**2 - 4*a*c
    result = {"type": "quadratic", "a": a, "b": b, "c": c, "discriminant": disc}

    if disc > 0:
        x1 = (-b + math.sqrt(disc)) / (2*a)
        x2 = (-b - math.sqrt(disc)) / (2*a)
        result["roots"] = [x1, x2]
        result["nature"] = "Two real distinct roots"
    elif disc == 0:
        x = -b / (2*a)
        result["roots"] = [x]
        result["nature"] = "One repeated real root"
    else:
        real = -b / (2*a)
        imag = math.sqrt(-disc) / (2*a)
        result["roots"] = [complex(real, imag), complex(real, -imag)]
        result["nature"] = "Two complex conjugate roots"

    result["vertex"] = (-b/(2*a), a*(-b/(2*a))**2 + b*(-b/(2*a)) + c)
    result["axis_of_symmetry"] = -b / (2*a)
    return result


def solve_cubic(a: float, b: float, c: float, d: float) -> dict:
    """Solve ax^3 + bx^2 + cx + d = 0 using Cardano's method."""
    if a == 0:
        return solve_quadratic(b, c, d)

    b, c, d = b/a, c/a, d/a

    p = c - b**2/3
    q = 2*b**3/27 - b*c/3 + d
    disc = (q/2)**2 + (p/3)**3

    result = {"type": "cubic", "p": p, "q": q, "discriminant": disc}

    if abs(p) < 1e-14 and abs(q) < 1e-14:
        roots = [0.0]
    elif disc >= 0:
        u = cmath.sqrt(disc) - q/2
        v = -cmath.sqrt(disc) - q/2
        u_r, u_i = u.real, u.imag
        v_r, v_i = v.real, v.imag
        su = cmath.sqrt(complex(u_r, u_i))
        sv = cmath.sqrt(complex(v_r, v_i))
        s = su + sv
        roots = [s - b/3]
        if abs(s) > 1e-14:
            roots.append((-s/2 - b/3) + (su - sv)*cmath.sqrt(3)/2j)
            roots.append((-s/2 - b/3) - (su - sv)*cmath.sqrt(3)/2j)
        else:
            w1 = complex(-0.5, math.sqrt(3)/2)
            w2 = complex(-0.5, -math.sqrt(3)/2)
            roots.append(su*w1 + su*w2 - b/3)
    else:
        r = math.sqrt((-p/3)**3)
        theta = math.acos(-q / (2*r))
        m = 2 * (r ** (1/3)) if r > 0 else 0
        x1 = m * math.cos(theta/3) - b/3
        x2 = m * math.cos((theta + 2*math.pi)/3) - b/3
        x3 = m * math.cos((theta + 4*math.pi)/3) - b/3
        roots = [x1, x2, x3]
        result["nature"] = "Three real roots (casus irreducibilis)"

    clean_roots = []
    for r in roots:
        if isinstance(r, complex):
            if abs(r.imag) < 1e-10:
                clean_roots.append(round(r.real, 10))
            else:
                clean_roots.append(complex(round(r.real, 10), round(r.imag, 10)))
        else:
            clean_roots.append(round(r, 10))

    result["roots"] = clean_roots
    result["nature"] = result.get("nature", "One real + two complex roots" if len(clean_roots) == 1 else f"{len(clean_roots)} roots")
    return result


def solve_system(augmented: List[List[float]]) -> dict:
    """Solve system of linear equations using Gaussian elimination with partial pivoting.
    Input: augmented matrix [[a11,a12,...,b1],[a21,a22,...,b2],...]"""
    n = len(augmented)
    if n == 0:
        return {"type": "error", "message": "Empty system"}
    m = len(augmented[0])
    if m != n + 1:
        return {"type": "error", "message": f"Expected {n}x{n+1} matrix, got {n}x{m}"}

    mat = [row[:] for row in augmented]
    pivot_cols = []
    row = 0

    for col in range(n):
        max_row = max(range(row, n), key=lambda r: abs(mat[r][col]))
        if abs(mat[max_row][col]) < 1e-12:
            continue
        mat[row], mat[max_row] = mat[max_row], mat[row]
        pivot = mat[row][col]
        for j in range(m):
            mat[row][j] /= pivot
        for r in range(n):
            if r != row and abs(mat[r][col]) > 1e-12:
                factor = mat[r][col]
                for j in range(m):
                    mat[r][j] -= factor * mat[row][j]
        pivot_cols.append(col)
        row += 1

    rank = len(pivot_cols)
    if rank < n:
        for r in range(rank, n):
            if abs(mat[r][-1]) > 1e-12:
                return {"type": "no_solution", "message": "System has no solution (inconsistent)"}
        free_vars = n - rank
        return {"type": "infinite", "message": f"Infinite solutions ({free_vars} free variable(s))",
                "rank": rank, "variables": n, "rref": mat}

    solution = [mat[i][-1] for i in range(n)]
    return {"type": "unique", "solutions": solution, "rref": mat}


def format_complex(z) -> str:
    if isinstance(z, (int, float)):
        return f"{z:.6g}"
    r, i = z.real, z.imag
    if abs(i) < 1e-10:
        return f"{r:.6g}"
    if abs(r) < 1e-10:
        return f"{i:.6g}i"
    sign = '+' if i >= 0 else '-'
    return f"{r:.6g} {sign} {abs(i):.6g}i"


def print_quadratic(result: dict):
    a, b, c = result['a'], result['b'], result['c']
    print(f"\n  Equation: {a}x^2 + {b}x + {c} = 0")
    print(f"  Discriminant (D): {result['discriminant']}")
    print(f"  Nature: {result['nature']}")
    print(f"  Roots:")
    for i, r in enumerate(result['roots'], 1):
        print(f"    x{i} = {format_complex(r)}")
    vx, vy = result['vertex']
    print(f"  Vertex: ({vx:.4f}, {vy:.4f})")
    print(f"  Axis of Symmetry: x = {result['axis_of_symmetry']:.4f}")


def print_cubic(result: dict):
    print(f"\n  Type: Cubic")
    print(f"  Nature: {result['nature']}")
    print(f"  Roots:")
    for i, r in enumerate(result['roots'], 1):
        print(f"    x{i} = {format_complex(r)}")


def print_system(result: dict, var_names=None):
    if var_names is None:
        n = len(result.get('solutions', result.get('rref', [[]])[:-1] if result.get('rref') else []))
        var_names = [f'x{i+1}' for i in range(n)]
    print(f"\n  Type: {result['type'].replace('_', ' ').title()}")
    if result['type'] == 'unique':
        for name, val in zip(var_names, result['solutions']):
            print(f"    {name} = {val:.6g}")
    else:
        print(f"    {result['message']}")


def demo():
    print("=" * 55)
    print("  EQUATION SOLVER DEMO")
    print("=" * 55)

    print("\n--- Linear: 3x + 7 = 0 ---")
    r = solve_linear(3, 7)
    print(f"  x = {r}")

    print("\n--- Quadratic: x^2 - 5x + 6 = 0 ---")
    print_quadratic(solve_quadratic(1, -5, 6))

    print("\n--- Quadratic: x^2 + 2x + 5 = 0 ---")
    print_quadratic(solve_quadratic(1, 2, 5))

    print("\n--- Quadratic: x^2 - 6x + 9 = 0 ---")
    print_quadratic(solve_quadratic(1, -6, 9))

    print("\n--- Cubic: x^3 - 6x^2 + 11x - 6 = 0 ---")
    print_cubic(solve_cubic(1, -6, 11, -6))

    print("\n--- Cubic: x^3 - 3x^2 + 3x - 1 = 0 ---")
    print_cubic(solve_cubic(1, -3, 3, -1))

    print("\n--- System: 2x + y - z = 8, -3x - y + 2z = -11, -2x + y + 2z = -3 ---")
    sys_result = solve_system([
        [2, 1, -1, 8],
        [-3, -1, 2, -11],
        [-2, 1, 2, -3],
    ])
    print_system(sys_result, ['x', 'y', 'z'])

    print("\n--- System: x + y = 3, 2x + 2y = 7 (inconsistent) ---")
    sys2 = solve_system([[1, 1, 3], [2, 2, 7]])
    print_system(sys2, ['x', 'y'])


if __name__ == "__main__":
    demo()
