#!/usr/bin/env python3
"""
Conway's Game of Life
Classic cellular automaton with multiple pattern presets,
ASCII rendering, generation counting, and statistics.
"""

import random
import time
from typing import List, Tuple, Set, Optional


class GameOfLife:
    """Conway's Game of Life simulation."""

    PATTERNS = {
        'glider': [(0,1),(1,2),(2,0),(2,1),(2,2)],
        'blinker': [(0,0),(0,1),(0,2)],
        'toad': [(0,1),(0,2),(0,3),(1,0),(1,1),(1,2)],
        'beacon': [(0,0),(0,1),(1,0),(2,3),(3,2),(3,3)],
        'pulsar': [
            (0,2),(0,3),(0,4),(0,8),(0,9),(0,10),
            (2,0),(2,5),(2,7),(2,12),
            (3,0),(3,5),(3,7),(3,12),
            (4,0),(4,5),(4,7),(4,12),
            (5,2),(5,3),(5,4),(5,8),(5,9),(5,10),
            (7,2),(7,3),(7,4),(7,8),(7,9),(7,10),
            (8,0),(8,5),(8,7),(8,12),
            (9,0),(9,5),(9,7),(9,12),
            (10,0),(10,5),(10,7),(10,12),
            (12,2),(12,3),(12,4),(12,8),(12,9),(12,10),
        ],
        'lwss': [(0,1),(0,4),(1,0),(2,0),(2,4),(3,0),(3,1),(3,2),(3,3)],
        'pentadecathlon': [
            (0,1),(1,1),(2,0),(2,2),(3,1),(4,1),(5,1),(6,1),(7,0),(7,2),(8,1),(9,1),
        ],
        'glider_gun': [
            (0,24),
            (1,22),(1,24),
            (2,12),(2,13),(2,20),(2,21),(2,34),(2,35),
            (3,11),(3,15),(3,20),(3,21),(3,34),(3,35),
            (4,0),(4,1),(4,10),(4,16),(4,20),(4,21),
            (5,0),(5,1),(5,10),(5,14),(5,16),(5,17),(5,22),(5,24),
            (6,10),(6,16),(6,24),
            (7,11),(7,15),
            (8,12),(8,13),
        ],
        'r_pentomino': [(0,1),(0,2),(1,0),(1,1),(2,1)],
        'diehard': [(0,6),(1,0),(1,1),(2,1),(2,5),(2,6),(2,7)],
        'acorn': [(0,1),(1,3),(2,0),(2,1),(2,4),(2,5),(2,6)],
    }

    def __init__(self, width: int = 60, height: int = 25):
        self.width = width
        self.height = height
        self.grid: Set[Tuple[int, int]] = set()
        self.generation = 0
        self.history = []

    def clear(self):
        self.grid.clear()
        self.generation = 0
        self.history.clear()

    def add_pattern(self, name: str, x: int = 0, y: int = 0):
        if name not in self.PATTERNS:
            raise ValueError(f"Unknown pattern: {name}. Available: {list(self.PATTERNS.keys())}")
        for px, py in self.PATTERNS[name]:
            self.grid.add((x + px, y + py))

    def add_cell(self, x: int, y: int):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid.add((x, y))

    def toggle_cell(self, x: int, y: int):
        if (x, y) in self.grid:
            self.grid.discard((x, y))
        else:
            self.add_cell(x, y)

    def randomize(self, density: float = 0.3):
        self.clear()
        for y in range(self.height):
            for x in range(self.width):
                if random.random() < density:
                    self.grid.add((x, y))

    def count_neighbors(self, x: int, y: int) -> int:
        count = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                if (x + dx, y + dy) in self.grid:
                    count += 1
        return count

    def step(self) -> bool:
        """Advance one generation. Returns True if grid changed."""
        candidates = set()
        for x, y in self.grid:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    candidates.add((x + dx, y + dy))

        new_grid = set()
        for x, y in candidates:
            if not (0 <= x < self.width and 0 <= y < self.height):
                continue
            n = self.count_neighbors(x, y)
            if (x, y) in self.grid:
                if n in (2, 3):
                    new_grid.add((x, y))
            else:
                if n == 3:
                    new_grid.add((x, y))

        changed = new_grid != self.grid
        self.history.append(len(self.grid))
        self.grid = new_grid
        self.generation += 1
        return changed

    def step_n(self, n: int) -> bool:
        for _ in range(n):
            if not self.step():
                return False
        return True

    def render(self, title: str = "") -> str:
        lines = []
        if title:
            lines.append(f"  {title}")
        header = f"  Gen: {self.generation}  |  Alive: {len(self.grid)}  |  {self.width}x{self.height}"
        lines.append(header)
        lines.append(f"  {'+' + '-' * (self.width * 2 - 1) + '+'}")
        for y in range(self.height):
            row = "  |"
            for x in range(self.width):
                row += ("\u2588\u2588" if (x, y) in self.grid else "  ")
            row += "|"
            lines.append(row)
        lines.append(f"  {'+' + '-' * (self.width * 2 - 1) + '+'}")
        return "\n".join(lines)

    @property
    def population(self) -> int:
        return len(self.grid)

    @property
    def is_stable(self) -> bool:
        if len(self.history) < 3:
            return False
        return self.history[-1] == self.history[-2] == self.history[-3]

    @property
    def is_dead(self) -> bool:
        return len(self.grid) == 0

    @property
    def population_history(self) -> List[int]:
        return self.history[:]

    def get_statistics(self) -> dict:
        return {
            'generation': self.generation,
            'population': self.population,
            'is_stable': self.is_stable,
            'is_dead': self.is_dead,
            'density': self.population / (self.width * self.height),
            'peak_population': max(self.history) if self.history else self.population,
        }


def demo():
    print("=" * 125)
    print("  CONWAY'S GAME OF LIFE")
    print("=" * 125)

    # Glider
    print("\n--- Glider (10 generations) ---")
    g = GameOfLife(20, 15)
    g.add_pattern('glider', 1, 1)
    print(g.render())
    for _ in range(10):
        g.step()
    print(g.render("After 10 generations:"))

    # Blinker
    print("\n--- Blinker (oscillator, period 2) ---")
    g2 = GameOfLife(10, 5)
    g2.add_pattern('blinker', 3, 2)
    print(g2.render())
    g2.step()
    print(g2.render("Gen 1:"))
    g2.step()
    print(g2.render("Gen 2 (back to start):"))

    # Random
    print("\n--- Random Initialization (density=0.35) ---")
    g3 = GameOfLife(50, 20)
    random.seed(123)
    g3.randomize(0.35)
    print(g3.render("Initial:"))
    for _ in range(20):
        g3.step()
    stats = g3.get_statistics()
    print(g3.render(f"After 20 generations: peak={stats['peak_population']}"))

    # R-pentomino (chaotic)
    print("\n--- R-pentomino (methuselah - chaotic growth) ---")
    g4 = GameOfLife(60, 25)
    g4.add_pattern('r_pentomino', 30, 12)
    print(g4.render())
    g4.step_n(50)
    print(g4.render(f"After 50 generations: population={g4.population}"))

    # Pulsar
    print("\n--- Pulsar (period 3 oscillator) ---")
    g5 = GameOfLife(20, 20)
    g5.add_pattern('pulsar', 4, 4)
    print(g5.render())
    g5.step_n(3)
    print(g5.render("After 3 generations (back to start):"))

    print("\n--- Available Patterns ---")
    for name, cells in GameOfLife.PATTERNS.items():
        print(f"  {name:<20} ({len(cells)} cells)")


if __name__ == "__main__":
    demo()
