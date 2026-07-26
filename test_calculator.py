#!/usr/bin/env python3
"""
Test Suite for Calculator Modules
"""

import unittest
import math
from calculator import add, subtract, multiply, divide, power, modulo
from advanced_calculator import AdvancedCalculator, CalculatorError


class TestBasicCalculator(unittest.TestCase):
    """Tests for basic calculator functions"""

    def test_add(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)
        self.assertEqual(add(0, 0), 0)
        self.assertEqual(add(1.5, 2.5), 4.0)

    def test_subtract(self):
        self.assertEqual(subtract(5, 3), 2)
        self.assertEqual(subtract(0, 5), -5)
        self.assertEqual(subtract(-2, -3), 1)

    def test_multiply(self):
        self.assertEqual(multiply(3, 4), 12)
        self.assertEqual(multiply(-2, 3), -6)
        self.assertEqual(multiply(0, 100), 0)
        self.assertEqual(multiply(1.5, 2), 3.0)

    def test_divide(self):
        self.assertEqual(divide(10, 2), 5)
        self.assertEqual(divide(7, 2), 3.5)
        self.assertEqual(divide(-10, 2), -5)
        
        with self.assertRaises(ValueError):
            divide(5, 0)

    def test_power(self):
        self.assertEqual(power(2, 3), 8)
        self.assertEqual(power(5, 0), 1)
        self.assertEqual(power(2, -1), 0.5)
        self.assertEqual(power(9, 0.5), 3)

    def test_modulo(self):
        self.assertEqual(modulo(10, 3), 1)
        self.assertEqual(modulo(17, 5), 2)
        self.assertEqual(modulo(10, 2), 0)


class TestAdvancedCalculator(unittest.TestCase):
    """Tests for advanced calculator"""

    def setUp(self):
        self.calc = AdvancedCalculator()

    # Basic arithmetic
    def test_add(self):
        self.assertEqual(self.calc.add(2, 3), 5)
        self.assertEqual(self.calc.add(1+2j, 2+3j), 3+5j)

    def test_subtract(self):
        self.assertEqual(self.calc.subtract(5, 3), 2)
        self.assertEqual(self.calc.subtract(1+2j, 2+3j), -1-1j)

    def test_multiply(self):
        self.assertEqual(self.calc.multiply(3, 4), 12)
        self.assertEqual(self.calc.multiply(1+2j, 2+3j), -4+7j)

    def test_divide(self):
        self.assertEqual(self.calc.divide(10, 2), 5)
        self.assertEqual(self.calc.divide(1+2j, 2+3j), (1+2j)/(2+3j))
        
        with self.assertRaises(ValueError):
            self.calc.divide(5, 0)

    def test_power(self):
        self.assertEqual(self.calc.power(2, 10), 1024)
        self.assertEqual(self.calc.power(4, 0.5), 2)

    def test_modulo(self):
        self.assertEqual(self.calc.modulo(17, 5), 2)

    def test_floor_divide(self):
        self.assertEqual(self.calc.floor_divide(17, 5), 3)
        self.assertEqual(self.calc.floor_divide(-17, 5), -4)
        
        with self.assertRaises(ValueError):
            self.calc.floor_divide(5, 0)

    # Scientific functions
    def test_sqrt(self):
        self.assertEqual(self.calc.sqrt(16), 4)
        self.assertAlmostEqual(self.calc.sqrt(2)**2, 2)
        # Negative numbers return complex
        result = self.calc.sqrt(-4)
        self.assertEqual(result, 2j)

    def test_cbrt(self):
        self.assertEqual(self.calc.cbrt(27), 3)
        self.assertEqual(self.calc.cbrt(-8), -2)
        self.assertAlmostEqual(self.calc.cbrt(8), 2)

    def test_log(self):
        self.assertEqual(self.calc.log(math.e), 1)
        self.assertEqual(self.calc.log(100, 10), 2)
        self.assertEqual(self.calc.log(8, 2), 3)
        
        with self.assertRaises(ValueError):
            self.calc.log(-1)
        with self.assertRaises(ValueError):
            self.calc.log(0)

    def test_log10(self):
        self.assertEqual(self.calc.log10(1000), 3)
        self.assertEqual(self.calc.log10(10), 1)
        
        with self.assertRaises(ValueError):
            self.calc.log10(-1)

    def test_ln(self):
        self.assertEqual(self.calc.ln(math.e), 1)
        self.assertAlmostEqual(self.calc.ln(1), 0)

    def test_exp(self):
        self.assertEqual(self.calc.exp(0), 1)
        self.assertAlmostEqual(self.calc.exp(1), math.e)

    def test_factorial(self):
        self.assertEqual(self.calc.factorial(0), 1)
        self.assertEqual(self.calc.factorial(1), 1)
        self.assertEqual(self.calc.factorial(5), 120)
        self.assertEqual(self.calc.factorial(10), 3628800)
        
        with self.assertRaises(ValueError):
            self.calc.factorial(-1)
        with self.assertRaises(ValueError):
            self.calc.factorial(3.5)

    # Trigonometric functions
    def test_sin(self):
        self.assertAlmostEqual(self.calc.sin(0), 0)
        self.assertAlmostEqual(self.calc.sin(math.pi/2), 1)
        self.assertAlmostEqual(self.calc.sin(math.pi), 0, places=10)

    def test_cos(self):
        self.assertAlmostEqual(self.calc.cos(0), 1)
        self.assertAlmostEqual(self.calc.cos(math.pi/2), 0, places=10)
        self.assertAlmostEqual(self.calc.cos(math.pi), -1)

    def test_tan(self):
        self.assertAlmostEqual(self.calc.tan(0), 0)
        self.assertAlmostEqual(self.calc.tan(math.pi/4), 1)

    def test_asin(self):
        self.assertAlmostEqual(self.calc.asin(0), 0)
        self.assertAlmostEqual(self.calc.asin(1), math.pi/2)
        self.assertAlmostEqual(self.calc.asin(-1), -math.pi/2)

    def test_acos(self):
        self.assertAlmostEqual(self.calc.acos(1), 0)
        self.assertAlmostEqual(self.calc.acos(0), math.pi/2)
        self.assertAlmostEqual(self.calc.acos(-1), math.pi)

    def test_atan(self):
        self.assertAlmostEqual(self.calc.atan(0), 0)
        self.assertAlmostEqual(self.calc.atan(1), math.pi/4)

    def test_atan2(self):
        self.assertAlmostEqual(self.calc.atan2(1, 1), math.pi/4)
        self.assertAlmostEqual(self.calc.atan2(0, 1), 0)

    # Hyperbolic functions
    def test_sinh(self):
        self.assertAlmostEqual(self.calc.sinh(0), 0)
        self.assertAlmostEqual(self.calc.sinh(1), math.sinh(1))

    def test_cosh(self):
        self.assertAlmostEqual(self.calc.cosh(0), 1)
        self.assertAlmostEqual(self.calc.cosh(1), math.cosh(1))

    def test_tanh(self):
        self.assertAlmostEqual(self.calc.tanh(0), 0)
        self.assertAlmostEqual(self.calc.tanh(1), math.tanh(1))

    # Angle conversion
    def test_degrees(self):
        self.assertEqual(self.calc.degrees(math.pi), 180)
        self.assertEqual(self.calc.degrees(math.pi/2), 90)

    def test_radians(self):
        self.assertEqual(self.calc.radians(180), math.pi)
        self.assertEqual(self.calc.radians(90), math.pi/2)

    # Constants
    def test_constants(self):
        self.assertAlmostEqual(self.calc.PI, math.pi)
        self.assertAlmostEqual(self.calc.E, math.e)
        self.assertAlmostEqual(self.calc.TAU, math.tau)
        self.assertEqual(self.calc.INF, float('inf'))
        self.assertNotEqual(self.calc.NAN, self.calc.NAN)  # NaN != NaN

    # Statistics
    def test_mean(self):
        self.assertEqual(self.calc.mean([1, 2, 3, 4, 5]), 3)
        self.assertEqual(self.calc.mean([10]), 10)
        self.assertEqual(self.calc.mean([1.5, 2.5, 3.0]), 7/3)
        
        with self.assertRaises(ValueError):
            self.calc.mean([])

    def test_median(self):
        self.assertEqual(self.calc.median([1, 2, 3, 4, 5]), 3)
        self.assertEqual(self.calc.median([1, 2, 3, 4]), 2.5)
        self.assertEqual(self.calc.median([5]), 5)
        
        with self.assertRaises(ValueError):
            self.calc.median([])

    def test_stdev(self):
        data = [1, 2, 3, 4, 5]
        expected = math.sqrt(sum((x - 3)**2 for x in data) / 4)
        self.assertAlmostEqual(self.calc.stdev(data), expected)
        
        with self.assertRaises(ValueError):
            self.calc.stdev([1])
        with self.assertRaises(ValueError):
            self.calc.stdev([])

    def test_variance(self):
        data = [1, 2, 3, 4, 5]
        expected = sum((x - 3)**2 for x in data) / 4
        self.assertAlmostEqual(self.calc.variance(data), expected)
        
        with self.assertRaises(ValueError):
            self.calc.variance([1])
        with self.assertRaises(ValueError):
            self.calc.variance([])

    def test_phase(self):
        self.assertAlmostEqual(self.calc.phase(1+1j), math.pi/4)
        self.assertAlmostEqual(self.calc.phase(1+0j), 0)
        self.assertAlmostEqual(self.calc.phase(-1+0j), math.pi)

    # Expression evaluation
    def test_evaluate_basic(self):
        self.assertEqual(self.calc.evaluate("2 + 3"), 5)
        self.assertEqual(self.calc.evaluate("10 - 4"), 6)
        self.assertEqual(self.calc.evaluate("6 * 7"), 42)
        self.assertEqual(self.calc.evaluate("20 / 4"), 5)
        self.assertEqual(self.calc.evaluate("2 ** 10"), 1024)
        self.assertEqual(self.calc.evaluate("17 % 5"), 2)
        self.assertEqual(self.calc.evaluate("17 // 5"), 3)

    def test_evaluate_scientific(self):
        self.assertEqual(self.calc.evaluate("sqrt(16)"), 4)
        self.assertAlmostEqual(self.calc.evaluate("cbrt(27)"), 3)
        self.assertEqual(self.calc.evaluate("log10(1000)"), 3)
        self.assertAlmostEqual(self.calc.evaluate("exp(1)"), math.e)
        self.assertEqual(self.calc.evaluate("factorial(5)"), 120)

    def test_evaluate_trig(self):
        self.assertAlmostEqual(self.calc.evaluate("sin(pi/2)"), 1)
        self.assertAlmostEqual(self.calc.evaluate("cos(pi)"), -1)
        self.assertAlmostEqual(self.calc.evaluate("tan(pi/4)"), 1)

    def test_evaluate_statistics(self):
        self.assertEqual(self.calc.evaluate("mean([1,2,3,4,5])"), 3)
        self.assertEqual(self.calc.evaluate("median([1,2,3,4,5])"), 3)
        self.assertAlmostEqual(self.calc.evaluate("stdev([1,2,3,4,5])"), math.sqrt(2.5))

    def test_evaluate_complex(self):
        result = self.calc.evaluate("abs(3 + 4j)")
        self.assertEqual(result, 5)
        result = self.calc.evaluate("phase(1 + 1j)")
        self.assertAlmostEqual(result, math.pi/4)

    def test_evaluate_constants(self):
        self.assertAlmostEqual(self.calc.evaluate("pi"), math.pi)
        self.assertAlmostEqual(self.calc.evaluate("e"), math.e)
        self.assertAlmostEqual(self.calc.evaluate("tau"), math.tau)

    def test_evaluate_precedence(self):
        self.assertEqual(self.calc.evaluate("2 + 3 * 4"), 14)
        self.assertEqual(self.calc.evaluate("(2 + 3) * 4"), 20)
        self.assertEqual(self.calc.evaluate("2 ** 3 ** 2"), 512)  # Right associative

    def test_evaluate_errors(self):
        with self.assertRaises(CalculatorError):
            self.calc.evaluate("5 / 0")
        
        with self.assertRaises(CalculatorError):
            self.calc.evaluate("import os")  # Not allowed
        
        with self.assertRaises(CalculatorError):
            self.calc.evaluate("__import__('os')")  # Not allowed
        
        with self.assertRaises(CalculatorError):
            self.calc.evaluate("undefined_function()")


class TestEdgeCases(unittest.TestCase):
    """Edge case tests"""

    def setUp(self):
        self.calc = AdvancedCalculator()

    def test_large_numbers(self):
        result = self.calc.evaluate("2 ** 100")
        self.assertEqual(result, 2**100)

    def test_precision(self):
        result = self.calc.evaluate("0.1 + 0.2")
        self.assertAlmostEqual(result, 0.3, places=10)

    def test_negative_sqrt(self):
        result = self.calc.sqrt(-9)
        self.assertEqual(result, 3j)

    def test_complex_operations(self):
        self.assertEqual(self.calc.add(1+2j, 3+4j), 4+6j)
        self.assertEqual(self.calc.multiply(1+1j, 1-1j), 2+0j)


if __name__ == "__main__":
    unittest.main()