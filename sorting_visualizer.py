#!/usr/bin/env python3
"""
Sorting Algorithm Visualizer
Visualize sorting algorithms step-by-step using ASCII bar charts.
Supports bubble, selection, insertion, merge, quick, and heap sort.
"""

import random
import copy
from typing import List, Tuple, Generator
from dataclasses import dataclass


@dataclass
class SortStep:
    """A single step in the sorting process."""
    array: List[int]
    comparing: Tuple[int, int] = ()
    swapping: Tuple[int, int] = ()
    sorted_indices: List[int] = None
    pivot: int = -1
    message: str = ""

    def __post_init__(self):
        if self.sorted_indices is None:
            self.sorted_indices = []


class ASCIIBarChart:
    """Render arrays as ASCII bar charts."""

    @staticmethod
    def render(step: SortStep, width: int = 60, height: int = 20) -> str:
        arr = step.array
        if not arr:
            return "  (empty)"
        max_val = max(arr) if max(arr) > 0 else 1
        bar_width = max(1, (width - len(arr) + 1) // len(arr))
        lines = []
        for row in range(height, 0, -1):
            threshold = (row / height) * max_val
            line = "  "
            for i, val in enumerate(arr):
                filled = val >= threshold
                if i in step.comparing:
                    ch = "\033[33m\u2588\033[0m"
                elif i in step.swapping:
                    ch = "\033[31m\u2588\033[0m"
                elif i in step.sorted_indices:
                    ch = "\033[32m\u2588\033[0m"
                elif i == step.pivot:
                    ch = "\033[35m\u2588\033[0m"
                elif filled:
                    ch = "\u2593"
                else:
                    ch = " "
                line += ch * bar_width + " "
            lines.append(line)
        nums = "  "
        for val in arr:
            nums += f"{val:<{bar_width + 1}}"
        lines.append(nums)
        return "\n".join(lines)


def bubble_sort(arr: List[int]) -> Generator[SortStep, None, None]:
    """Bubble sort with step generation."""
    a = arr[:]
    n = len(a)
    sorted_idx = []
    yield SortStep(a[:], message="Initial array")
    for i in range(n):
        swapped = False
        for j in range(n - 1 - i):
            yield SortStep(a[:], comparing=(j, j + 1), sorted_indices=sorted_idx,
                           message=f"Pass {i+1}: comparing a[{j}]={a[j]} and a[{j+1}]={a[j+1]}")
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                yield SortStep(a[:], swapping=(j, j + 1), sorted_indices=sorted_idx,
                               message=f"Swapped: {a[j+1]} <-> {a[j]}")
        sorted_idx.append(n - 1 - i)
        if not swapped:
            sorted_idx = list(range(n))
            yield SortStep(a[:], sorted_indices=sorted_idx, message="No swaps needed - sorted!")
            break
    sorted_idx = list(range(n))
    yield SortStep(a[:], sorted_indices=sorted_idx, message="Bubble Sort complete!")


def selection_sort(arr: List[int]) -> Generator[SortStep, None, None]:
    """Selection sort with step generation."""
    a = arr[:]
    n = len(a)
    sorted_idx = []
    yield SortStep(a[:], message="Initial array")
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            yield SortStep(a[:], comparing=(min_idx, j), sorted_indices=sorted_idx,
                           message=f"Finding min in unsorted part: a[{min_idx}]={a[min_idx]} vs a[{j}]={a[j]}")
            if a[j] < a[min_idx]:
                min_idx = j
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
            yield SortStep(a[:], swapping=(i, min_idx), sorted_indices=sorted_idx,
                           message=f"Swapped: a[{i}] <-> a[{min_idx}]")
        sorted_idx.append(i)
    yield SortStep(a[:], sorted_indices=list(range(n)), message="Selection Sort complete!")


def insertion_sort(arr: List[int]) -> Generator[SortStep, None, None]:
    """Insertion sort with step generation."""
    a = arr[:]
    n = len(a)
    yield SortStep(a[:], message="Initial array")
    sorted_idx = [0]
    for i in range(1, n):
        key = a[i]
        j = i - 1
        yield SortStep(a[:], comparing=(i, j), sorted_indices=sorted_idx,
                       message=f"Inserting a[{i}]={key} into sorted portion")
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            yield SortStep(a[:], swapping=(j, j + 1), sorted_indices=sorted_idx,
                           message=f"Shifting a[{j}]={a[j]} right")
            j -= 1
        a[j + 1] = key
        sorted_idx.append(i)
        yield SortStep(a[:], sorted_indices=sorted_idx,
                       message=f"Inserted {key} at position {j+1}")
    yield SortStep(a[:], sorted_indices=list(range(n)), message="Insertion Sort complete!")


def quick_sort(arr: List[int]) -> Generator[SortStep, None, None]:
    """Quick sort with step generation."""
    a = arr[:]
    sorted_idx = []
    yield SortStep(a[:], message="Initial array")

    def _qs(lo, hi):
        nonlocal sorted_idx
        if lo >= hi:
            if lo == hi:
                sorted_idx.append(lo)
            return
        pivot_val = a[hi]
        yield SortStep(a[:], pivot=hi, sorted_indices=sorted_idx,
                       message=f"Pivot: a[{hi}]={pivot_val}")
        i = lo
        for j in range(lo, hi):
            yield SortStep(a[:], comparing=(j, hi), pivot=hi, sorted_indices=sorted_idx,
                           message=f"Comparing a[{j}]={a[j]} with pivot {pivot_val}")
            if a[j] <= pivot_val:
                a[i], a[j] = a[j], a[i]
                yield SortStep(a[:], swapping=(i, j), pivot=hi, sorted_indices=sorted_idx,
                               message=f"Swapped a[{i}] <-> a[{j}]")
                i += 1
        a[i], a[hi] = a[hi], a[i]
        sorted_idx.append(i)
        yield SortStep(a[:], pivot=i, sorted_indices=sorted_idx,
                       message=f"Pivot placed at index {i} (value={a[i]})")
        _qs(lo, i - 1)
        _qs(i + 1, hi)

    _qs(0, len(a) - 1)
    yield SortStep(a[:], sorted_indices=list(range(len(a))), message="Quick Sort complete!")


def merge_sort(arr: List[int]) -> Generator[SortStep, None, None]:
    """Merge sort with step generation."""
    a = arr[:]
    sorted_idx = []
    yield SortStep(a[:], message="Initial array")

    def _ms(lo, hi):
        nonlocal sorted_idx
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        _ms(lo, mid)
        _ms(mid + 1, hi)
        left = a[lo:mid+1]
        right = a[mid+1:hi+1]
        i = j = k = lo
        while i < len(left) and j < len(right):
            yield SortStep(a[:], comparing=(lo + i, mid + 1 + j), sorted_indices=sorted_idx,
                           message=f"Merging: {left[i]} vs {right[j]}")
            if left[i] <= right[j]:
                a[k] = left[i]; i += 1
            else:
                a[k] = right[j]; j += 1
            yield SortStep(a[:], sorted_indices=sorted_idx, message=f"Placed {a[k]} at index {k}")
            k += 1
        while i < len(left):
            a[k] = left[i]; i += 1; k += 1
        while j < len(right):
            a[k] = right[j]; j += 1; k += 1
        if lo == 0 and hi == len(a) - 1:
            sorted_idx = list(range(len(a)))
        yield SortStep(a[:], sorted_indices=sorted_idx, message=f"Merged [{lo}..{hi}]")

    _ms(0, len(a) - 1)
    yield SortStep(a[:], sorted_indices=list(range(len(a))), message="Merge Sort complete!")


ALGORITHMS = {
    "bubble": ("Bubble Sort", "O(n^2)", "Stable", bubble_sort),
    "selection": ("Selection Sort", "O(n^2)", "Unstable", selection_sort),
    "insertion": ("Insertion Sort", "O(n^2)", "Stable", insertion_sort),
    "quick": ("Quick Sort", "O(n log n)*", "Unstable", quick_sort),
    "merge": ("Merge Sort", "O(n log n)", "Stable", merge_sort),
}


def demo():
    print("=" * 65)
    print("  SORTING ALGORITHM VISUALIZER")
    print("=" * 65)

    random.seed(42)
    arr = [random.randint(1, 30) for _ in range(15)]
    print(f"\n  Original array: {arr}")
    print(f"  Size: {len(arr)} elements\n")

    for name, (display_name, complexity, stability, func) in ALGORITHMS.items():
        print(f"\n{'─' * 65}")
        print(f"  {display_name} | {complexity} | {stability}")
        print(f"{'─' * 65}")
        steps = list(func(arr))
        if len(steps) > 8:
            indices = [0, 1, 2, len(steps)//2, len(steps)-2, len(steps)-1]
            for idx in indices:
                step = steps[idx]
                print(ASCIIBarChart.render(step, width=55, height=12))
                print(f"  {step.message}")
                if idx != indices[-1]:
                    print("  ...")
        else:
            for step in steps:
                print(ASCIIBarChart.render(step, width=55, height=12))
                print(f"  {step.message}")
        print(f"  Steps: {len(steps)}")


if __name__ == "__main__":
    demo()
