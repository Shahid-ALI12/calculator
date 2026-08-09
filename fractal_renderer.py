#!/usr/bin/env python3
"""
ASCII Fractal Renderer
Render Mandelbrot and Julia sets as ASCII art.
Supports custom zoom, color maps, and multiple fractal types.
"""

import math
from typing import List, Tuple, Optional


class ASCIIFractal:
    """Render fractals as ASCII art."""

    CHARS_DARK = ' .:-=+*#%@'
    CHARS_LIGHT = ' .░▒▓█'
    CHARS_BLOCKS = ' ░▓█'
    CHARS_DIGITS = ' .0123456789'
    CHARS_STARS = ' .+*'
    CHARS_DENSE = ' .·:oO@#'

    COLOR_MAPS = {
        'grayscale': CHARS_DARK,
        'blocks': CHARS_BLOCKS,
        'light': CHARS_LIGHT,
        'digits': CHARS_DIGITS,
        'stars': CHARS_STARS,
        'dense': CHARS_DENSE,
    }

    @staticmethod
    def mandelbrot(
        width: int = 80, height: int = 40,
        x_min: float = -2.5, x_max: float = 1.0,
        y_min: float = -1.2, y_max: float = 1.2,
        max_iter: int = 50, char_map: str = 'grayscale',
    ) -> str:
        chars = ASCIIFractal.COLOR_MAPS.get(char_map, ASCIIFractal.COLOR_MAPS['grayscale'])
        lines = []
        for row in range(height):
            line = ''
            for col in range(width):
                cx = x_min + (x_max - x_min) * col / width
                cy = y_min + (y_max - y_min) * row / height
                x, y = 0.0, 0.0
                iteration = 0
                while x*x + y*y <= 4 and iteration < max_iter:
                    x, y = x*x - y*y + cx, 2*x*y + cy
                    iteration += 1
                if iteration == max_iter:
                    line += chars[-1]
                else:
                    idx = int((iteration / max_iter) * (len(chars) - 1))
                    line += chars[min(idx, len(chars) - 1)]
            lines.append(line)
        return '\n'.join(lines)

    @staticmethod
    def julia(
        c_real: float = -0.7, c_imag: float = 0.27015,
        width: int = 80, height: int = 40,
        x_min: float = -1.8, x_max: float = 1.8,
        y_min: float = -1.2, y_max: float = 1.2,
        max_iter: int = 50, char_map: str = 'grayscale',
    ) -> str:
        chars = ASCIIFractal.COLOR_MAPS.get(char_map, ASCIIFractal.COLOR_MAPS['grayscale'])
        lines = []
        for row in range(height):
            line = ''
            for col in range(width):
                zx = x_min + (x_max - x_min) * col / width
                zy = y_min + (y_max - y_min) * row / height
                iteration = 0
                while zx*zx + zy*zy <= 4 and iteration < max_iter:
                    zx, zy = zx*zx - zy*zy + c_real, 2*zx*zy + c_imag
                    iteration += 1
                if iteration == max_iter:
                    line += chars[-1]
                else:
                    idx = int((iteration / max_iter) * (len(chars) - 1))
                    line += chars[min(idx, len(chars) - 1)]
            lines.append(line)
        return '\n'.join(lines)

    @staticmethod
    def burning_ship(
        width: int = 80, height: int = 40,
        x_min: float = -2.0, x_max: float = 1.5,
        y_min: float = -2.0, y_max: float = 0.5,
        max_iter: int = 50, char_map: str = 'grayscale',
    ) -> str:
        chars = ASCIIFractal.COLOR_MAPS.get(char_map, ASCIIFractal.COLOR_MAPS['grayscale'])
        lines = []
        for row in range(height):
            line = ''
            for col in range(width):
                cx = x_min + (x_max - x_min) * col / width
                cy = y_min + (y_max - y_min) * row / height
                x, y = 0.0, 0.0
                iteration = 0
                while x*x + y*y <= 4 and iteration < max_iter:
                    x, y = abs(x)*abs(x) - abs(y)*abs(y) + cx, 2*abs(x)*abs(y) + cy
                    iteration += 1
                if iteration == max_iter:
                    line += chars[-1]
                else:
                    idx = int((iteration / max_iter) * (len(chars) - 1))
                    line += chars[min(idx, len(chars) - 1)]
            lines.append(line)
        return '\n'.join(lines)

    @staticmethod
    def zoom_info(x_min, x_max, y_min, y_max):
        return {
            'center_x': (x_min + x_max) / 2,
            'center_y': (y_min + y_max) / 2,
            'zoom_x': 3.5 / (x_max - x_min) if x_max != x_min else 0,
            'zoom_y': 2.4 / (y_max - y_min) if y_max != y_min else 0,
        }


# Interesting Julia set constants
JULIA_PRESETS = {
    'dendrite': (-0.1, 0.651),
    'spiral': (-0.7, 0.27015),
    'rabbit': (-0.123, 0.745),
    'siegel': (-0.391, -0.587),
    'dragon': (-0.8, 0.156),
    'starfish': (-0.75, 0.0),
    'lightning': (-0.7269, 0.1889),
    'galaxy': (0.285, 0.01),
    'flower': (-0.4, 0.6),
    'seahorse': (-0.75, 0.11),
}

# Interesting Mandelbrot zoom coordinates
MANDELBROT_ZOOMS = {
    'full': (-2.5, 1.0, -1.2, 1.2),
    'seahorse_valley': (-0.77, -0.73, 0.08, 0.11),
    'elephant_valley': (0.25, 0.40, -0.05, 0.05),
    'mini_brot': (-1.768, -1.764, -0.001, 0.001),
    'spiral': (-0.7463, -0.7453, 0.1127, 0.1137),
}


def demo():
    print('=' * 82)
    print('  ASCII FRACTAL RENDERER')
    print('=' * 82)

    print('\n--- Mandelbrot Set (full view, 80x35) ---')
    print(ASCIIFractal.mandelbrot(80, 35, char_map='blocks'))

    print('\n--- Julia Set: Spiral (-0.7, 0.27) ---')
    print(ASCIIFractal.julia(-0.7, 0.27015, 80, 30, char_map='dense'))

    print('\n--- Julia Set: Rabbit (-0.123, 0.745) ---')
    print(ASCIIFractal.julia(-0.123, 0.745, 80, 30, char_map='stars'))

    print('\n--- Burning Ship Fractal ---')
    print(ASCIIFractal.burning_ship(80, 35, char_map='grayscale'))

    print('\n--- Mandelbrot Zoom: Seahorse Valley ---')
    z = MANDELBROT_ZOOMS['seahorse_valley']
    print(ASCIIFractal.mandelbrot(80, 30, *z, max_iter=80, char_map='light'))
    info = ASCIIFractal.zoom_info(*z)
    print(f'  Center: ({info["center_x"]:.4f}, {info["center_y"]:.4f}), Zoom: {info["zoom_x"]:.0f}x')

    print('\n--- Available Julia Presets ---')
    for name, (cr, ci) in JULIA_PRESETS.items():
        print(f'  {name:<15} c = {cr} + {ci}i')

    print('\n--- Available Mandelbrot Zooms ---')
    for name, coords in MANDELBROT_ZOOMS.items():
        print(f'  {name:<20} ({coords[0]}, {coords[2]}) -> ({coords[1]}, {coords[3]})')


if __name__ == '__main__':
    demo()
