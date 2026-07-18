#!/usr/bin/env python3
"""
Advanced Calculator Module
Scientific and advanced mathematical operations
"""

import math
import cmath
from typing import Union, List, Tuple

Number = Union[int, float, complex]

class AdvancedCalculator:
    """Advanced scientific calculator with extended mathematical functions"""
    
    # Basic arithmetic
    @staticmethod
    def add(a: Number, b: Number) -> Number:
        return a + b
    
    @staticmethod
    def subtract(a: Number, b: Number) -> Number:
        return a - b
    
    @staticmethod
    def multiply(a: Number, b: Number) -> Number:
        return a * b
    
    @staticmethod
    def divide(a: Number, b: Number) -> Number:
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    
    @staticmethod
    def power(a: Number, b: Number) -> Number:
        return a ** b
    
    @staticmethod
    def modulo(a: Number, b: Number) -> Number:
        return a % b
    
    @staticmethod
    def floor_divide(a: Number, b: Number) -> Number:
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a // b
    
    # Scientific functions
    @staticmethod
    def sqrt(x: Number) -> Number:
        if isinstance(x, (int, float)) and x < 0:
            return cmath.sqrt(x)
        return math.sqrt(x)
    
    @staticmethod
    def cbrt(x: Number) -> Number:
        return x ** (1/3) if x >= 0 else -((-x) ** (1/3))
    
    @staticmethod
    def log(x: Number, base: float = math.e) -> Number:
        if x <= 0:
            raise ValueError("Logarithm undefined for non-positive numbers")
        return math.log(x, base)
    
    @staticmethod
    def log10(x: Number) -> Number:
        if x <= 0:
            raise ValueError("Logarithm undefined for non-positive numbers")
        return math.log10(x)
    
    @staticmethod
    def ln(x: Number) -> Number:
        return AdvancedCalculator.log(x)
    
    @staticmethod
    def exp(x: Number) -> Number:
        return math.exp(x)
    
    @staticmethod
    def factorial(n: int) -> int:
        if n < 0 or not isinstance(n, int):
            raise ValueError("Factorial only defined for non-negative integers")
        return math.factorial(n)
    
    # Trigonometric functions
    @staticmethod
    def sin(x: Number) -> Number:
        return math.sin(x)
    
    @staticmethod
    def cos(x: Number) -> Number:
        return math.cos(x)
    
    @staticmethod
    def tan(x: Number) -> Number:
        return math.tan(x)
    
    @staticmethod
    def asin(x: Number) -> Number:
        return math.asin(x)
    
    @staticmethod
    def acos(x: Number) -> Number:
        return math.acos(x)
    
    @staticmethod
    def atan(x: Number) -> Number:
        return math.atan(x)
    
    @staticmethod
    def atan2(y: Number, x: Number) -> Number:
        return math.atan2(y, x)
    
    # Hyperbolic functions
    @staticmethod
    def sinh(x: Number) -> Number:
        return math.sinh(x)
    
    @staticmethod
    def cosh(x: Number) -> Number:
        return math.cosh(x)
    
    @staticmethod
    def tanh(x: Number) -> Number:
        return math.tanh(x)
    
    # Angle conversion
    @staticmethod
    def degrees(x: Number) -> Number:
        return math.degrees(x)
    
    @staticmethod
    def radians(x: Number) -> Number:
        return math.radians(x)
    
    # Constants
    PI = math.pi
    E = math.e
    TAU = math.tau
    INF = float('inf')
    NAN = float('nan')
    
    # Statistics
    @staticmethod
    def mean(data: List[Number]) -> float:
        if not data:
            raise ValueError("Cannot calculate mean of empty sequence")
        return sum(data) / len(data)
    
    @staticmethod
    def median(data: List[Number]) -> float:
        if not data:
            raise ValueError("Cannot calculate median of empty sequence")
        sorted_data = sorted(data)
        n = len(sorted_data)
        mid = n // 2
        if n % 2 == 0:
            return (sorted_data[mid - 1] + sorted_data[mid]) / 2
        return sorted_data[mid]
    
    @staticmethod
    def stdev(data: List[Number]) -> float:
        if len(data) < 2:
            raise ValueError("Need at least 2 data points for standard deviation")
        mean = AdvancedCalculator.mean(data)
        variance = sum((x - mean) ** 2 for x in data) / (len(data) - 1)
        return math.sqrt(variance)
    
    @staticmethod
    def variance(data: List[Number]) -> float:
        if len(data) < 2:
            raise ValueError("Need at least 2 data points for variance")
        mean = AdvancedCalculator.mean(data)
        return sum((x - mean) ** 2 for x in data) / (len(data) - 1)


def demo():
    """Demo of advanced calculator features"""
    calc = AdvancedCalculator()
    
    print("=== Advanced Calculator Demo ===\n")
    
    # Basic operations
    print("Basic Operations:")
    print(f"  15 + 25 = {calc.add(15, 25)}")
    print(f"  50 - 30 = {calc.subtract(50, 30)}")
    print(f"  7 * 8 = {calc.multiply(7, 8)}")
    print(f"  100 / 4 = {calc.divide(100, 4)}")
    print(f"  2 ^ 10 = {calc.power(2, 10)}")
    print(f"  17 % 5 = {calc.modulo(17, 5)}")
    print(f"  17 // 5 = {calc.floor_divide(17, 5)}")
    
    # Scientific functions
    print("\nScientific Functions:")
    print(f"  √16 = {calc.sqrt(16)}")
    print(f"  ³√27 = {calc.cbrt(27)}")
    print(f"  ln(e) = {calc.ln(math.e)}")
    print(f"  log10(1000) = {calc.log10(1000)}")
    print(f"  e^2 = {calc.exp(2)}")
    print(f"  5! = {calc.factorial(5)}")
    
    # Trigonometry
    print("\nTrigonometry (radians):")
    print(f"  sin(π/2) = {calc.sin(math.pi/2)}")
    print(f"  cos(π) = {calc.cos(math.pi)}")
    print(f"  tan(π/4) = {calc.tan(math.pi/4)}")
    
    # Hyperbolic
    print("\nHyperbolic:")
    print(f"  sinh(1) = {calc.sinh(1)}")
    print(f"  cosh(1) = {calc.cosh(1)}")
    print(f"  tanh(1) = {calc.tanh(1)}")
    
    # Constants
    print("\nConstants:")
    print(f"  π = {calc.PI}")
    print(f"  e = {calc.E}")
    print(f"  τ = {calc.TAU}")
    
    # Statistics
    print("\nStatistics:")
    data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    print(f"  Data: {data}")
    print(f"  Mean: {calc.mean(data)}")
    print(f"  Median: {calc.median(data)}")
    print(f"  Std Dev: {calc.stdev(data):.4f}")
    print(f"  Variance: {calc.variance(data):.4f}")
    
    # Complex numbers
    print("\nComplex Numbers:")
    c1 = 3 + 4j
    c2 = 1 + 2j
    print(f"  (3+4i) + (1+2i) = {calc.add(c1, c2)}")
    print(f"  (3+4i) * (1+2i) = {calc.multiply(c1, c2)}")
    print(f"  √(-4) = {calc.sqrt(-4)}")


if __name__ == "__main__":
    demo()