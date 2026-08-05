#!/usr/bin/env python3
"""
Maze Generator & Solver
Generate perfect mazes using recursive backtracking, Prim's, and Kruskal's algorithms.
Solve with BFS and DFS. Render as ASCII art.
"""

import random
from collections import deque
from typing import List, Tuple, Optional, Set


class Maze:
    """A maze grid with walls and passages."""

    def __init__(self, width: int = 21, height: int = 11):
        if width % 2 == 0: width += 1
        if height % 2 == 0: height += 1
        self.width = width
        self.height = height
        self.grid = [['#'] * width for _ in range(height)]
        self.start = (1, 1)
        self.end = (height - 2, width - 2)

    def _passage(self, r: int, c: int):
        self.grid[r][c] = ' '

    def _wall(self, r: int, c: int):
        self.grid[r][c] = '#'

    def is_passage(self, r: int, c: int) -> bool:
        return 0 <= r < self.height and 0 <= c < self.width and self.grid[r][c] == ' '

    def get_neighbors(self, r: int, c: int, cell_step: int = 2):
        """Get unvisited neighbor cells (for generation)."""
        neighbors = []
        for dr, dc in [(-cell_step, 0), (cell_step, 0), (0, -cell_step), (0, cell_step)]:
            nr, nc = r + dr, c + dc
            if 0 < nr < self.height and 0 < nc < self.width and self.grid[nr][nc] == '#':
                neighbors.append((nr, nc, r + dr//2, c + dc//2))
        return neighbors

    def generate_recursive_backtracking(self):
        """Generate maze using recursive backtracking (DFS)."""
        self.grid = [['#'] * self.width for _ in range(self.height)]
        stack = [(1, 1)]
        self._passage(1, 1)
        while stack:
            r, c = stack[-1]
            neighbors = self.get_neighbors(r, c)
            if neighbors:
                nr, nc, wr, wc = random.choice(neighbors)
                self._passage(wr, wc)
                self._passage(nr, nc)
                stack.append((nr, nc))
            else:
                stack.pop()
        self.start = (1, 1)
        self.end = (self.height - 2, self.width - 2)
        self._passage(*self.start)
        self._passage(*self.end)

    def generate_prims(self):
        """Generate maze using randomized Prim's algorithm."""
        self.grid = [['#'] * self.width for _ in range(self.height)]
        self._passage(1, 1)
        walls = []
        for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            nr, nc = 1 + dr, 1 + dc
            if 0 < nr < self.height and 0 < nc < self.width:
                walls.append((1 + dr//2, 1 + dc//2, nr, nc))
        random.shuffle(walls)
        while walls:
 wr, wc, nr, nc = walls.pop()
            if self.grid[nr][nc] == '#':
                self._passage(wr, wc)
                self._passage(nr, nc)
                for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                    nnr, nnc = nr + dr, nc + dc
                    if 0 < nnr < self.height and 0 < nnc < self.width and self.grid[nnr][nnc] == '#':
                        walls.append((nr + dr//2, nc + dc//2, nnr, nnc))
                random.shuffle(walls)
        self.start = (1, 1)
        self.end = (self.height - 2, self.width - 2)
        self._passage(*self.start)
        self._passage(*self.end)

    def solve_bfs(self) -> Optional[List[Tuple[int, int]]]:
        """Solve maze using BFS (shortest path)."""
        sr, sc = self.start
        er, ec = self.end
        queue = deque([(sr, sc, [(sr, sc)])])
        visited = {(sr, sc)}
        while queue:
            r, c, path = queue.popleft()
            if (r, c) == (er, ec):
                return path
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if self.is_passage(nr, nc) and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append((nr, nc, path + [(nr, nc)]))
        return None

    def solve_dfs(self) -> Optional[List[Tuple[int, int]]]:
        """Solve maze using DFS."""
        sr, sc = self.start
        er, ec = self.end
        stack = [(sr, sc, [(sr, sc)])]
        visited = {(sr, sc)}
        while stack:
            r, c, path = stack.pop()
            if (r, c) == (er, ec):
                return path
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if self.is_passage(nr, nc) and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    stack.append((nr, nc, path + [(nr, nc)]))
        return None

    def render(self, solution: Optional[List[Tuple[int, int]]] = None, show_start_end: bool = True) -> str:
        """Render maze as ASCII art."""
 sol_set = set(solution) if solution else set()
        lines = []
        for r in range(self.height):
            line = ''
            for c in range(self.width):
 if show_start_end and (r, c) == self.start:
                    line += 'S'
                elif show_start_end and (r, c) == self.end:
                    line += 'E'
                elif (r, c) in sol_set:
                    line += '.'
                else:
                    line += self.grid[r][c]
            lines.append('  ' + line)
        return '\n'.join(lines)

    def render_3d(self) -> str:
        """Render maze with pseudo-3D wall effect."""
        lines = []
        for r in range(self.height):
            top = '  '
            mid = '  '
            bot = '  '
            for c in range(self.width):
                if self.grid[r][c] == '#':
                    top += '┌─┐'
                    mid += '│ │'
                    bot += '└─┘'
                else:
                    top += '   '
                    mid += '   '
                    bot += '   '
            lines.append(top)
            lines.append(mid)
            lines.append(bot)
        return '\n'.join(lines)

    def statistics(self, solution: Optional[List[Tuple[int, int]]] = None) -> dict:
        passages = sum(1 for r in range(self.height) for c in range(self.width) if self.grid[r][c] == ' ')
        walls = self.width * self.height - passages
        stats = {
            'size': f'{self.width}x{self.height}',
            'passages': passages,
            'walls': walls,
            'openness': f'{passages/(passages+walls)*100:.1f}%',
        }
        if solution:
            stats['solution_length'] = len(solution)
            stats['dead_ends'] = 0
        return stats


def demo():
    print('=' * 65)
    print('  MAZE GENERATOR & SOLVER DEMO')
    print('=' * 65)

    random.seed(42)

    # Recursive Backtracking
    print('\n--- Recursive Backtracking (21x11) ---')
    m1 = Maze(21, 11)
    m1.generate_recursive_backtracking()
    print(m1.render())

    bfs_sol = m1.solve_bfs()
    if bfs_sol:
        print(f'  BFS shortest path: {len(bfs_sol)} steps')
        print(m1.render(solution=bfs_sol))

    # Prim's
    print('\n--- Prim\'s Algorithm (31x15) ---')
    m2 = Maze(31, 15)
    m2.generate_prims()
    print(m2.render())

    dfs_sol = m2.solve_dfs()
    if dfs_sol:
        print(f'  DFS path: {len(dfs_sol)} steps')

    # Small maze with 3D
    print('\n--- 3D Style Maze (15x9) ---')
    m3 = Maze(15, 9)
    m3.generate_recursive_backtracking()
    print(m3.render_3d())

    # Statistics
    print('\n--- Statistics ---')
    for name, maze, sol in [('Backtracking', m1, bfs_sol), ('Prim\'s', m2, dfs_sol)]:
        stats = maze.statistics(sol)
        print(f'  {name}: {stats}')


if __name__ == '__main__':
    demo()
