"""
Fractal Generator - Mandelbrot, Julia Set, Sierpinski Triangle & Koch Snowflake
Generates stunning fractals in ASCII art and numerical data output.
No external dependencies - pure Python math magic!
"""

import math
import random
from collections import defaultdict


class MandelbrotSet:
    """Generates Mandelbrot set fractal in ASCII."""

    CHARS = " .:-=+*#%@"

    def __init__(self, width=80, height=40, max_iter=50):
        self.width = width
        self.height = height
        self.max_iter = max_iter

    def _escape_time(self, cx, cy):
        """Calculate escape time for a point in the complex plane."""
        zx, zy = 0.0, 0.0
        for i in range(self.max_iter):
            zx2, zy2 = zx * zx, zy * zy
            if zx2 + zy2 > 4.0:
                return i
            zy = 2.0 * zx * zy + cy
            zx = zx2 - zy2 + cx
        return self.max_iter

    def generate(self, x_min=-2.5, x_max=1.0, y_min=-1.0, y_max=1.0):
        """Generate ASCII Mandelbrot set.

        Args:
            x_min, x_max: Real axis range
            y_min, y_max: Imaginary axis range

        Returns:
            List of strings (each row of the fractal)
        """
        rows = []
        x_range = x_max - x_min
        y_range = y_max - y_min
        for row in range(self.height):
            line = []
            cy = y_min + (row / self.height) * y_range
            for col in range(self.width):
                cx = x_min + (col / self.width) * x_range
                iterations = self._escape_time(cx, cy)
                char_idx = int((iterations / self.max_iter) * (len(self.CHARS) - 1))
                line.append(self.CHARS[char_idx])
            rows.append("".join(line))
        return rows

    def get_stats(self, x_min=-2.5, x_max=1.0, y_min=-1.0, y_max=1.0):
        """Calculate statistics about the Mandelbrot set in a region."""
        in_set = 0
        total = self.width * self.height
        iteration_counts = defaultdict(int)
        for row in range(self.height):
            cy = y_min + (row / self.height) * (y_max - y_min)
            for col in range(self.width):
                cx = x_min + (col / self.width) * (x_max - x_min)
                iters = self._escape_time(cx, cy)
                iteration_counts[iters] += 1
                if iters == self.max_iter:
                    in_set += 1
        return {
            "total_points": total,
            "points_in_set": in_set,
            "points_escaped": total - in_set,
            "set_percentage": (in_set / total) * 100,
            "unique_iteration_counts": len(iteration_counts),
            "most_common_iter": max(iteration_counts, key=iteration_counts.get),
        }


class JuliaSet:
    """Generates Julia set fractals for various constants c."""

    CHARS = " .',-~:;=!*#$@"

    # Famous Julia set constants
    PRESETS = {
        "dendrite": complex(-1, 0),
        "spiral": complex(0.285, 0.01),
        "rabbit": complex(-0.123, 0.745),
        "siegel_disk": complex(-0.391, -0.587),
        "starfish": complex(-0.75, 0.11),
        "lightning": complex(-0.1, 0.651),
        "galaxy": complex(0.355, 0.355),
        "snowflake": complex(-0.4, 0.6),
    }

    def __init__(self, width=80, height=40, max_iter=60):
        self.width = width
        self.height = height
        self.max_iter = max_iter

    def _compute(self, c, zx, zy):
        for i in range(self.max_iter):
            zx2, zy2 = zx * zx, zy * zy
            if zx2 + zy2 > 4.0:
                return i
            zy = 2.0 * zx * zy + c.imag
            zx = zx2 - zy2 + c.real
        return self.max_iter

    def generate(self, c=None, x_min=-1.5, x_max=1.5, y_min=-1.0, y_max=1.0):
        """Generate ASCII Julia set.

        Args:
            c: Complex constant (use name string for presets or complex number)
            x_min, x_max, y_min, y_max: View window

        Returns:
            List of strings (each row)
        """
        if c is None:
            c = complex(-0.7, 0.27015)
        elif isinstance(c, str):
            c = self.PRESETS.get(c, complex(-0.7, 0.27015))

        rows = []
        for row in range(self.height):
            line = []
            zy = y_min + (row / self.height) * (y_max - y_min)
            for col in range(self.width):
                zx = x_min + (col / self.width) * (x_max - x_min)
                iters = self._compute(c, zx, zy)
                idx = int((iters / self.max_iter) * (len(self.CHARS) - 1))
                line.append(self.CHARS[idx])
            rows.append("".join(line))
        return rows

    def list_presets(self):
        """Return list of available preset names."""
        return list(self.PRESETS.keys())


class SierpinskiTriangle:
    """Sierpinski Triangle using Chaos Game method (ASCII)."""

    def __init__(self, width=80, height=40, points=15000):
        self.width = width
        self.height = height
        self.points = points

    def generate(self):
        """Generate Sierpinski triangle using the chaos game algorithm.

        The chaos game works by:
        1. Pick a random starting point
        2. Randomly choose one of 3 vertices of a triangle
        3. Move halfway from current point to chosen vertex
        4. Plot the new point
        5. Repeat

        Returns:
            List of strings (ASCII canvas)
        """
        canvas = [[" " for _ in range(self.width)] for _ in range(self.height)]

        margin_x = 2
        margin_y = 1
        usable_w = self.width - 2 * margin_x
        usable_h = self.height - 2 * margin_y

        vertices = [
            (margin_x + usable_w // 2, margin_y),
            (margin_x, margin_y + usable_h),
            (margin_x + usable_w, margin_y + usable_h),
        ]

        x, y = vertices[0]
        for _ in range(self.points):
            vx, vy = random.choice(vertices)
            x = (x + vx) / 2
            y = (y + vy) / 2
            px, py = int(x), int(y)
            if 0 <= px < self.width and 0 <= py < self.height:
                chars = [".", "*", "#", "@", "o"]
                canvas[py][px] = random.choice(chars)

        return ["".join(row) for row in canvas]


class KochSnowflake:
    """Koch Snowflake curve generator using L-system approach."""

    def __init__(self, depth=4):
        self.depth = depth

    def _koch_curve_points(self, p1, p2, depth):
        """Recursively generate Koch curve points."""
        if depth == 0:
            return [p1]

        x1, y1 = p1
        x2, y2 = p2

        dx, dy = x2 - x1, y2 - y1

        a = (x1 + dx / 3, y1 + dy / 3)
        b = (x1 + dx / 2 - dy * math.sqrt(3) / 6, y1 + dy / 2 + dx * math.sqrt(3) / 6)
        c = (x1 + 2 * dx / 3, y1 + 2 * dy / 3)

        points = []
        points.extend(self._koch_curve_points(p1, a, depth - 1))
        points.extend(self._koch_curve_points(a, b, depth - 1))
        points.extend(self._koch_curve_points(b, c, depth - 1))
        points.extend(self._koch_curve_points(c, p2, depth - 1))
        return points

    def generate_ascii(self, width=80, height=40):
        """Generate Koch snowflake as ASCII art.

        Args:
            width, height: Canvas dimensions

        Returns:
            List of strings (ASCII canvas)
        """
        cx, cy = width / 2, height / 2
        size = min(width, height) * 0.7

        h = size * math.sqrt(3) / 2
        v1 = (cx, cy - h * 2 / 3)
        v2 = (cx - size / 2, cy + h / 3)
        v3 = (cx + size / 2, cy + h / 3)

        all_points = []
        all_points.extend(self._koch_curve_points(v1, v2, self.depth))
        all_points.extend(self._koch_curve_points(v2, v3, self.depth))
        all_points.extend(self._koch_curve_points(v3, v1, self.depth))

        canvas = [[" " for _ in range(width)] for _ in range(height)]
        for px, py in all_points:
            ix, iy = int(round(px)), int(round(py))
            if 0 <= ix < width and 0 <= iy < height:
                canvas[iy][ix] = "*"

        return ["".join(row) for row in canvas]

    def get_properties(self):
        """Calculate mathematical properties of the Koch snowflake."""
        n_segments = 3 * (4 ** self.depth)
        segment_length = (1 / 3) ** self.depth
        perimeter = n_segments * segment_length
        area = (2 / 5) * (3 / 4) * (4 / 3) ** (2 * self.depth) if self.depth > 0 else (3 ** 0.5) / 4
        return {
            "depth": self.depth,
            "number_of_segments": n_segments,
            "segment_length": round(segment_length, 10),
            "perimeter": round(perimeter, 6),
            "dimension": round(math.log(4) / math.log(3), 6),
            "area_approx": round(area, 6),
        }


class FractalTree:
    """ASCII fractal tree generator with adjustable parameters."""

    def __init__(self, length=12, angle=25, depth=8, shrink=0.72):
        self.length = length
        self.angle = angle
        self.depth = depth
        self.shrink = shrink
        self.canvas = None
        self.canvas_w = 0
        self.canvas_h = 0

    def _draw_branch(self, x, y, length, angle_deg, depth):
        if depth == 0 or length < 1:
            return

        rad = math.radians(angle_deg)
        x2 = x + length * math.sin(rad)
        y2 = y - length * math.cos(rad)

        steps = max(int(length), 1)
        for i in range(steps + 1):
            t = i / steps
            px = int(x + t * (x2 - x))
            py = int(y + t * (y2 - y))
            if 0 <= px < self.canvas_w and 0 <= py < self.canvas_h:
                if depth > self.depth * 0.6:
                    self.canvas[py][px] = "#"
                elif depth > self.depth * 0.3:
                    self.canvas[py][px] = "*"
                else:
                    chars = [".", ":", "+"]
                    self.canvas[py][px] = chars[depth % len(chars)]

        spread = self.angle
        new_len = length * self.shrink
        self._draw_branch(x2, y2, new_len, angle_deg - spread, depth - 1)
        self._draw_branch(x2, y2, new_len, angle_deg + spread, depth - 1)

    def generate(self, width=80, height=50):
        """Generate an ASCII fractal tree.

        Args:
            width, height: Canvas size

        Returns:
            List of strings (ASCII canvas)
        """
        self.canvas_w = width
        self.canvas_h = height
        self.canvas = [[" " for _ in range(width)] for _ in range(height)]
        self._draw_branch(width // 2, height - 2, self.length, 0, self.depth)
        return ["".join(row) for row in self.canvas]


class BarnsleyFern:
    """Barnsley Fern fractal using Iterated Function System (IFS)."""

    def __init__(self, width=60, height=50, points=50000):
        self.width = width
        self.height = height
        self.points = points

    def generate(self):
        """Generate Barnsley fern using IFS transformations.

        Uses 4 affine transformations with probabilities:
        - f1 (1%): stem
        - f2 (85%): successively smaller leaflets
        - f3 (7%): largest left leaflet
        - f4 (7%): largest right leaflet

        Returns:
            List of strings (ASCII canvas)
        """
        canvas = [[" " for _ in range(self.width)] for _ in range(self.height)]

        x, y = 0.0, 0.0
        for _ in range(self.points):
            r = random.random()
            if r < 0.01:
                nx = 0
                ny = 0.16 * y
            elif r < 0.86:
                nx = 0.85 * x + 0.04 * y
                ny = -0.04 * x + 0.85 * y + 1.6
            elif r < 0.93:
                nx = 0.2 * x - 0.26 * y
                ny = 0.23 * x + 0.22 * y + 1.6
            else:
                nx = -0.15 * x + 0.28 * y
                ny = 0.26 * x + 0.24 * y + 0.44
            x, y = nx, ny

            px = int(self.width / 2 + x * self.width / 11)
            py = int(self.height - 1 - (y / 10.5) * self.height)

            if 0 <= px < self.width and 0 <= py < self.height:
                canvas[py][px] = "#"

        return ["".join(row) for row in canvas]


def print_fractal(rows, title=""):
    """Helper to print a fractal with an optional title."""
    if title:
        width = max(len(r) for r in rows) if rows else 40
        print(f"\n  {'=' * (width + 4)}")
        print(f"  | {title:^{width}} |")
        print(f"  {'=' * (width + 4)}")
    for row in rows:
        print(f"  {row}")


def demo():
    """Run all fractal demonstrations."""
    print("=" * 60)
    print("  FRACTAL GENERATOR - Collection of Mathematical Art")
    print("=" * 60)

    # 1. Mandelbrot Set
    print("\n[1] MANDELBROT SET")
    mandelbrot = MandelbrotSet(width=80, height=30, max_iter=50)
    rows = mandelbrot.generate()
    print_fractal(rows, "Mandelbrot Set")
    stats = mandelbrot.get_stats()
    print(f"\n  Stats: {stats['set_percentage']:.1f}% of points are in the set")

    # 2. Julia Set
    print("\n[2] JULIA SET - Spiral")
    julia = JuliaSet(width=70, height=30, max_iter=50)
    rows = julia.generate(c="spiral")
    print_fractal(rows, "Julia Set (Spiral)")
    print(f"  Available presets: {julia.list_presets()}")

    # 3. Sierpinski Triangle
    print("\n[3] SIERPINSKI TRIANGLE (Chaos Game)")
    sierpinski = SierpinskiTriangle(width=70, height=35, points=20000)
    rows = sierpinski.generate()
    print_fractal(rows, "Sierpinski Triangle")

    # 4. Koch Snowflake
    print("\n[4] KOCH SNOWFLAKE")
    koch = KochSnowflake(depth=3)
    rows = koch.generate_ascii(width=80, height=40)
    print_fractal(rows, f"Koch Snowflake (depth={koch.depth})")
    props = koch.get_properties()
    print(f"  Fractal dimension: {props['dimension']}")
    print(f"  Segments: {props['number_of_segments']}")
    print(f"  Perimeter: {props['perimeter']}")

    # 5. Fractal Tree
    print("\n[5] FRACTAL TREE")
    tree = FractalTree(length=14, angle=22, depth=9, shrink=0.7)
    rows = tree.generate(width=80, height=45)
    print_fractal(rows, "Fractal Tree")

    # 6. Barnsley Fern
    print("\n[6] BARNSLEY FERN")
    fern = BarnsleyFern(width=50, height=45, points=40000)
    rows = fern.generate()
    print_fractal(rows, "Barnsley Fern")

    print("\n" + "=" * 60)
    print("  All 6 fractals rendered successfully!")
    print("=" * 60)


if __name__ == "__main__":
    demo()
