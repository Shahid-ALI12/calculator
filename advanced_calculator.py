#!/usr/bin/env python3
"""
Advanced Scientific Calculator
A comprehensive calculator with scientific functions, statistics, complex numbers, and expression evaluation.
"""

import math
import cmath
from typing import Union, List, Any

Number = Union[int, float, complex]
NumberList = List[Number]


class CalculatorError(Exception):
    """Custom exception for calculator errors"""
    pass


class AdvancedCalculator:
    """Advanced scientific calculator with extensive mathematical functions."""
    
    # Constants
    PI = math.pi
    E = math.e
    TAU = math.tau
    INF = float('inf')
    NAN = float('nan')
    
    # Basic arithmetic operations
    @staticmethod
    def add(a: Number, b: Number) -> Number:
        """Addition: a + b"""
        return a + b
    
    @staticmethod
    def subtract(a: Number, b: Number) -> Number:
        """Subtraction: a - b"""
        return a - b
    
    @staticmethod
    def multiply(a: Number, b: Number) -> Number:
        """Multiplication: a * b"""
        return a * b
    
    @staticmethod
    def divide(a: Number, b: Number) -> Number:
        """Division: a / b"""
        if b == 0:
            raise CalculatorError("Division by zero")
        return a / b
    
    @staticmethod
    def power(a: Number, b: Number) -> Number:
        """Exponentiation: a ** b"""
        return a ** b
    
    @staticmethod
    def modulo(a: Number, b: Number) -> Number:
        """Modulo: a % b"""
        if b == 0:
            raise CalculatorError("Modulo by zero")
        return a % b
    
    @staticmethod
    def floor_divide(a: Number, b: Number) -> Number:
        """Floor division: a // b"""
        if b == 0:
            raise CalculatorError("Floor division by zero")
        return a // b
    
    # Scientific functions
    @staticmethod
    def sqrt(x: Number) -> Number:
        """Square root: √x"""
        if isinstance(x, (int, float)) and x < 0:
            return cmath.sqrt(x)
        return math.sqrt(x)
    
    @staticmethod
    def cbrt(x: Number) -> Number:
        """Cube root: ³√x"""
        if x >= 0:
            return x ** (1/3)
        return -((-x) ** (1/3))
    
    @staticmethod
    def log(x: Number, base: Number = math.e) -> Number:
        """Logarithm: log_base(x)"""
        if x <= 0:
            raise CalculatorError("Logarithm undefined for non-positive numbers")
        if base <= 0 or base == 1:
            raise CalculatorError("Invalid logarithm base")
        return math.log(x, base)
    
    @staticmethod
    def log10(x: Number) -> Number:
        """Base-10 logarithm"""
        if x <= 0:
            raise CalculatorError("Logarithm undefined for non-positive numbers")
        return math.log10(x)
    
    @staticmethod
    def ln(x: Number) -> Number:
        """Natural logarithm: ln(x)"""
        if x <= 0:
            raise CalculatorError("Natural logarithm undefined for non-positive numbers")
        return math.log(x)
    
    @staticmethod
    def exp(x: Number) -> Number:
        """Exponential: e^x"""
        return math.exp(x)
    
    @staticmethod
    def factorial(n: int) -> int:
        """Factorial: n!"""
        if not isinstance(n, int) or n < 0:
            raise CalculatorError("Factorial requires non-negative integer")
        return math.factorial(n)
    
    # Trigonometric functions (radians)
    @staticmethod
    def sin(x: Number) -> Number:
        """Sine: sin(x)"""
        return math.sin(x)
    
    @staticmethod
    def cos(x: Number) -> Number:
        """Cosine: cos(x)"""
        return math.cos(x)
    
    @staticmethod
    def tan(x: Number) -> Number:
        """Tangent: tan(x)"""
        return math.tan(x)
    
    @staticmethod
    def asin(x: Number) -> Number:
        """Arcsine: asin(x)"""
        if isinstance(x, (int, float)) and (x < -1 or x > 1):
            return cmath.asin(x)
        return math.asin(x)
    
    @staticmethod
    def acos(x: Number) -> Number:
        """Arccosine: acos(x)"""
        if isinstance(x, (int, float)) and (x < -1 or x > 1):
            return cmath.acos(x)
        return math.acos(x)
    
    @staticmethod
    def atan(x: Number) -> Number:
        """Arctangent: atan(x)"""
        return math.atan(x)
    
    @staticmethod
    def atan2(y: Number, x: Number) -> Number:
        """Two-argument arctangent: atan2(y, x)"""
        return math.atan2(y, x)
    
    # Hyperbolic functions
    @staticmethod
    def sinh(x: Number) -> Number:
        """Hyperbolic sine"""
        return math.sinh(x)
    
    @staticmethod
    def cosh(x: Number) -> Number:
        """Hyperbolic cosine"""
        return math.cosh(x)
    
    @staticmethod
    def tanh(x: Number) -> Number:
        """Hyperbolic tangent"""
        return math.tanh(x)
    
    # Angle conversion
    @staticmethod
    def degrees(rad: Number) -> Number:
        """Radians to degrees"""
        return math.degrees(rad)
    
    @staticmethod
    def radians(deg: Number) -> Number:
        """Degrees to radians"""
        return math.radians(deg)
    
    # Statistics functions
    @staticmethod
    def mean(data: NumberList) -> float:
        """Arithmetic mean"""
        if not data:
            raise CalculatorError("Cannot calculate mean of empty sequence")
        return sum(data) / len(data)
    
    @staticmethod
    def median(data: NumberList) -> float:
        """Median (middle value)"""
        if not data:
            raise CalculatorError("Cannot calculate median of empty sequence")
        sorted_data = sorted(data)
        n = len(sorted_data)
        mid = n // 2
        if n % 2 == 0:
            return (sorted_data[mid - 1] + sorted_data[mid]) / 2
        return float(sorted_data[mid])
    
    @staticmethod
    def stdev(data: NumberList) -> float:
        """Sample standard deviation"""
        if len(data) < 2:
            raise CalculatorError("Need at least 2 data points for standard deviation")
        mean = AdvancedCalculator.mean(data)
        variance = sum((x - mean) ** 2 for x in data) / (len(data) - 1)
        return math.sqrt(variance)
    
    @staticmethod
    def variance(data: NumberList) -> float:
        """Sample variance"""
        if len(data) < 2:
            raise CalculatorError("Need at least 2 data points for variance")
        mean = AdvancedCalculator.mean(data)
        return sum((x - mean) ** 2 for x in data) / (len(data) - 1)
    
    @staticmethod
    def phase(z: complex) -> float:
        """Phase (argument) of a complex number"""
        return cmath.phase(z)
    
    def evaluate(self, expression: str) -> Number:
        """
        Safely evaluate a mathematical expression string.
        Supports: basic arithmetic, scientific functions, constants, statistics, complex numbers.
        """
        # Define allowed names
        allowed_names = {
            # Constants
            'pi': self.PI, 'e': self.E, 'tau': self.TAU,
            'inf': self.INF, 'nan': self.NAN,
            # Basic operations
            'add': self.add, 'subtract': self.subtract, 'multiply': self.multiply,
            'divide': self.divide, 'power': self.power, 'modulo': self.modulo,
            'floor_divide': self.floor_divide,
            # Scientific
            'sqrt': self.sqrt, 'cbrt': self.cbrt, 'log': self.log, 'log10': self.log10,
            'ln': self.ln, 'exp': self.exp, 'factorial': self.factorial,
            # Trigonometric
            'sin': self.sin, 'cos': self.cos, 'tan': self.tan,
            'asin': self.asin, 'acos': self.acos, 'atan': self.atan, 'atan2': self.atan2,
            # Hyperbolic
            'sinh': self.sinh, 'cosh': self.cosh, 'tanh': self.tanh,
            # Angle conversion
            'degrees': self.degrees, 'radians': self.radians,
            # Statistics
            'mean': self.mean, 'median': self.median, 'stdev': self.stdev, 'variance': self.variance,
            # Complex
            'complex': complex, 'real': lambda z: z.real if isinstance(z, complex) else z,
            'imag': lambda z: z.imag if isinstance(z, complex) else 0,
            'abs': abs, 'phase': self.phase,
            # Built-ins
            'abs': abs, 'round': round, 'min': min, 'max': max,
            'sum': sum, 'len': len,
        }
        
        # Sanitize expression - only allow safe characters
        allowed_chars = set('0123456789+-*/().%^ ,[]_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZj')
        if not all(c in allowed_chars for c in expression):
            raise CalculatorError(f"Invalid characters in expression: {expression}")
        
        # Replace ^ with ** for power
        expression = expression.replace('^', '**')
        
        try:
            # Compile and evaluate safely
            code = compile(expression, '<string>', 'eval')
            # Check for disallowed names
            for name in code.co_names:
                if name not in allowed_names:
                    raise CalculatorError(f"Use of '{name}' not allowed")
            result = eval(code, {"__builtins__": {}}, allowed_names)
            return result
        except CalculatorError:
            raise
        except ZeroDivisionError:
            raise CalculatorError("Division by zero")
        except Exception as e:
            raise CalculatorError(f"Invalid expression: {e}")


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

    # Expression evaluation
    print("\nExpression Evaluation:")
    expressions = [
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "2 ** 10",
        "sqrt(16) + cbrt(27)",
        "sin(pi/2) + cos(0)",
        "log10(1000)",
        "mean([1,2,3,4,5])",
        "stdev([1,2,3,4,5])",
        "abs(3 + 4j)",
        "phase(1 + 1j)",
        "factorial(5)",
    ]
    for expr in expressions:
        try:
            result = calc.evaluate(expr)
            print(f"  {expr} = {result}")
        except Exception as e:
            print(f"  {expr} = Error: {e}")


if __name__ == "__main__":
    demo()