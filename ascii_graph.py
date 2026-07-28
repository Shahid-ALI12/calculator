#!/usr/bin/env python3
"""
ASCII Function Plotter
Plot mathematical functions in the terminal using ASCII art.
Supports multiple functions, custom ranges, and different plot styles.
No external dependencies required.
"""

import math
import sys
from typing import List, Callable, Optional, Tuple


class ASCIIGraph:
    """Plot mathematical functions as ASCII art in the terminal."""

    CHARS_BRAILLE = ' ⠁⠂⠄⡀⡁⡂⡄⢀⢁⢂⢄⠐⠈⠊⠔⢐⢈⢊⢔⠒⠑⠓⠕⢒⢑⢓⢕⠃⠇⠋⠗⢃⢇⢋⢗⠘⠚⠞⠶⢘⢚⢞⢶⠸⠚⠾⠿⢸⢺⢾⢿⣀⣁⣂⣄⣌⣍⣎⣏⣐⣑⣒⣓⣔⣕⣖⣗⣘⣙⣚⣛⣜⣝⣞⣟⣠⣡⣢⣣⣤⣥⣦⣧⣨⣩⣪⣫⣬⣭⣮⣯⣰⣱⣲⣳⣴⣵⣶⣷⣸⣹⣺⣻⣼⣽⣾⣿'
    CHARS_DENSE = ' .:-=+*#%@'
    CHARS_SIMPLE = ' .+*#'

    DEFAULT_FUNCS = {
        'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
        'sqrt': lambda x: math.sqrt(x) if x >= 0 else None,
        'log': lambda x: math.log(x) if x > 0 else None,
        'abs': abs, 'exp': math.exp,
        'x2': lambda x: x ** 2, 'x3': lambda x: x ** 3,
        '1/x': lambda x: 1/x if x != 0 else None,
        'sinc': lambda x: math.sin(x)/x if x != 0 else 1.0,
        'gauss': lambda x: math.exp(-x*x/2),
        'saw': lambda x: x - math.floor(x),
        'step': lambda x: 1.0 if x >= 0 else 0.0,
    }

    def __init__(
        self,
        width: int = 80,
        height: int = 24,
        x_range: Tuple[float, float] = (-10, 10),
        y_range: Optional[Tuple[float, float]] = None,
        char_set: str = 'dense',
    ):
        self.width = width
        self.height = height
        self.x_min, self.x_max = x_range
        self.y_range = y_range
        self.char_set = char_set
        self.functions: List[Tuple[str, Callable, str]] = []  # (name, func, marker)
        self._markers = ['*', '#', '+', '@', 'o', '^', '~', '%']

    def add_function(self, name: str, func: Callable, marker: Optional[str] = None) -> 'ASCIIGraph':
        """Add a function to plot. Returns self for chaining."""
        m = marker or self._markers[len(self.functions) % len(self._markers)]
        self.functions.append((name, func, m))
        return self

    def add_builtin(self, name: str) -> 'ASCIIGraph':
        """Add a built-in function by name."""
        if name not in self.DEFAULT_FUNCS:
            raise ValueError(f"Unknown function: {name}. Available: {list(self.DEFAULT_FUNCS.keys())}")
        return self.add_function(name, self.DEFAULT_FUNCS[name])

    def add_expression(self, expr: str, name: Optional[str] = None) -> 'ASCIIGraph':
        """Add a function from a math expression string."""
        safe_ns = {
            '__builtins__': {},
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'sqrt': math.sqrt, 'log': math.log, 'log10': math.log10,
            'exp': math.exp, 'abs': abs, 'pi': math.pi, 'e': math.e,
            'ceil': math.ceil, 'floor': math.floor,
        }
        code = compile(expr, '<graph>', 'eval')
        for n in code.co_names:
            if n not in safe_ns and n != 'x':
                raise ValueError(f"Unknown in expression: '{n}'")

        def f(x):
            safe_ns['x'] = x
            try:
                return eval(code, safe_ns)
            except Exception:
                return None

        return self.add_function(name or expr, f)

    def plot(self) -> str:
        """Generate the ASCII plot as a string."""
        if not self.functions:
            raise ValueError("No functions to plot. Use add_function() or add_builtin().")

        x_step = (self.x_max - self.x_min) / self.width

        # Compute all y values
        all_ys = []
        func_ys = []
        for _, func, _ in self.functions:
            ys = []
            for i in range(self.width):
                x = self.x_min + (i + 0.5) * x_step
                try:
                    y = func(x)
                    if y is not None and math.isfinite(y):
                        ys.append(y)
                        all_ys.append(y)
                except Exception:
                    ys.append(None)
            func_ys.append(ys)

        if not all_ys:
            return "  No valid points to plot."

        # Determine y range
        if self.y_range:
            y_min, y_max = self.y_range
        else:
            y_min = min(all_ys)
            y_max = max(all_ys)
            padding = (y_max - y_min) * 0.1 or 1.0
            y_min -= padding
            y_max += padding

        y_step = (y_max - y_min) / self.height

        # Build canvas
        canvas = [[' '] * self.width for _ in range(self.height)]

        # Draw axes
        for i in range(self.width):
            x = self.x_min + (i + 0.5) * x_step
            if abs(x) < x_step * 0.5:
                for j in range(self.height):
                    if canvas[j][i] == ' ':
                        canvas[j][i] = '│'
        for j in range(self.height):
            y = y_max - (j + 0.5) * y_step
            if abs(y) < y_step * 0.5:
                for i in range(self.width):
                    if canvas[j][i] == ' ':
                        canvas[j][i] = '─'
        # Origin
        for i in range(self.width):
            x = self.x_min + (i + 0.5) * x_step
            if abs(x) < x_step * 0.5:
                for j in range(self.height):
                    y = y_max - (j + 0.5) * y_step
                    if abs(y) < y_step * 0.5:
                        canvas[j][i] = '┼'

        # Plot functions
        for fi, ys in enumerate(func_ys):
            _, _, marker = self.functions[fi]
            for i, y in enumerate(ys):
                if y is None:
                    continue
                j = int((y_max - y) / y_step)
                j = max(0, min(self.height - 1, j))
                if canvas[j][i] in (' ', '│', '─', '┼'):
                    canvas[j][i] = marker

        # Build output string
        lines = []
        y_ticks = self._nice_ticks(y_min, y_max, 6)
        x_ticks = self._nice_ticks(self.x_min, self.x_max, 10)
        max_label = max(len(self._fmt_tick(t)) for t in y_ticks) + 2

        for j in range(self.height):
            y = y_max - (j + 0.5) * y_step
            label = self._pick_label(y, y_ticks)
            line = f"{label:>{max_label}}│{''.join(canvas[j])}│"
            lines.append(line)

        # X-axis labels
        bottom = ' ' * max_label + '└' + '─' * self.width + '┘'
        lines.append(bottom)

        x_labels = {}
        for t in x_ticks:
            i = int((t - self.x_min) / x_step)
            i = max(0, min(self.width - 1, i))
            x_labels[i] = self._fmt_tick(t)

        for row in range(2):
            line = ' ' * (max_label + 1)
            for i in range(self.width):
                if i in x_labels:
                    lbl = x_labels[i]
                    start = (row * (len(lbl) // 2 + 1))
                    if start < len(lbl):
                        line += lbl[start]
                    else:
                        line += ' '
                else:
                    line += ' '
            lines.append(line)

        # Title / legend
        legend_parts = []
        for name, _, marker in self.functions:
            legend_parts.append(f"[{marker}] {name}")
        lines.append('')
        lines.append(f"  {'  |  '.join(legend_parts)}")

        return '\n'.join(lines)

    def show(self):
        """Print the plot to stdout."""
        print(self.plot())

    def _nice_ticks(self, lo, hi, count):
        """Generate nice tick values for an axis."""
        if lo == hi:
            return [lo]
        raw = (hi - lo) / max(count, 1)
        mag = 10 ** math.floor(math.log10(raw))
        res = raw / mag
        if res <= 1.5:
            nice = 1
        elif res <= 3:
            nice = 2
        elif res <= 7:
            nice = 5
        else:
            nice = 10
        step = nice * mag
        ticks = []
        t = math.ceil(lo / step) * step
        while t <= hi:
            ticks.append(t)
            t += step
        return ticks

    def _fmt_tick(self, val):
        if val == int(val) and abs(val) < 1e6:
            return str(int(val))
        return f"{val:.2g}"

    def _pick_label(self, y, ticks):
        best = min(ticks, key=lambda t: abs(t - y))
        if abs(best - y) < (ticks[1] - ticks[0]) * 0.3 if len(ticks) > 1 else 1:
            return self._fmt_tick(best)
        return ''


def demo():
    """Demo of ASCII graph plotter."""
    print("=" * 90)
    print("  ASCII GRAPH PLOTTER DEMO")
    print("=" * 90)
    print()

    # Plot 1: Sine and Cosine
    print("--- Sine & Cosine ---")
    g = ASCIIGraph(width=80, height=20, x_range=(-2*math.pi, 2*math.pi))
    g.add_builtin('sin').add_builtin('cos')
    g.show()

    print()
    print("--- Quadratic & Square Root ---")
    g2 = ASCIIGraph(width=80, height=20, x_range=(-5, 10))
    g2.add_expression('x**2 - 4*x + 3', 'x²-4x+3')
    g2.add_builtin('sqrt')
    g2.show()

    print()
    print("--- Gaussian Bell Curve ---")
    g3 = ASCIIGraph(width=80, height=18, x_range=(-4, 4), y_range=(-0.1, 1.1))
    g3.add_builtin('gauss')
    g3.show()

    print()
    print("--- Sinc Function ---")
    g4 = ASCIIGraph(width=80, height=20, x_range=(-20, 20), y_range=(-0.4, 1.2))
    g4.add_builtin('sinc')
    g4.show()

    print()
    print("--- Step Function ---")
    g5 = ASCIIGraph(width=80, height=12, x_range=(-5, 5), y_range=(-0.5, 1.5))
    g5.add_builtin('step')
    g5.show()


if __name__ == "__main__":
    demo()
