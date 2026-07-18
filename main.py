#!/usr/bin/env python3
"""
Main CLI Calculator Module
Entry point for the advanced calculator CLI.
"""

import sys
from advanced_calculator import AdvancedCalculator, CalculatorError


def main():
    """Main CLI entry point for the calculator."""
    calc = AdvancedCalculator()
    
    if len(sys.argv) < 2:
        print("Advanced Scientific Calculator")
        print("=" * 40)
        print("Usage: python main.py <expression>")
        print("\nExamples:")
        print("  python main.py '2 + 3'")
        print("  python main.py 'sqrt(16)'")
        print("  python main.py 'sin(pi/2)'")
        print("  python main.py 'mean([1,2,3,4,5])'")
        print("\nAvailable functions:")
        print("  Basic: +, -, *, /, **, %, //")
        print("  Scientific: sqrt, cbrt, log, log10, ln, exp, factorial")
        print("  Trigonometric: sin, cos, tan, asin, acos, atan")
        print("  Hyperbolic: sinh, cosh, tanh")
        print("  Constants: pi, e, tau")
        print("  Statistics: mean, median, stdev, variance")
        print("  Complex: complex, real, imag, abs, phase")
        print("\nConstants: pi, e, tau, inf, nan")
        return
    
    expression = " ".join(sys.argv[1:])
    
    try:
        result = calc.evaluate(expression)
        # Print result nicely
        if isinstance(result, complex):
            if result.imag == 0:
                print(result.real)
            elif result.real == 0:
                print(f"{result.imag}j")
            else:
                print(f"{result.real}{result.imag:+}j")
        elif isinstance(result, float):
            # Print cleanly
            if result == int(result):
                print(int(result))
            else:
                print(result)
        else:
            print(result)
    except CalculatorError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()