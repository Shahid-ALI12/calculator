#!/usr/bin/env python3
"""
Number Base Converter Module
Convert numbers between Binary, Octal, Decimal, Hexadecimal,
and any custom base (2-36). Also includes IP address, color code,
and bitwise operations.
"""

import re
from typing import Tuple, Optional


class BaseConverter:
    """Convert numbers between different bases (2-36)."""

    DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    PREFIXES = {
        2: "0b", 8: "0o", 10: "", 16: "0x",
    }
    NAMES = {
        2: "Binary", 8: "Octal", 10: "Decimal", 16: "Hexadecimal",
        3: "Ternary", 4: "Quaternary", 5: "Quinary", 6: "Senary",
        7: "Septenary", 9: "Nonary", 12: "Duodecimal",
        20: "Vigesimal", 32: "Base32", 36: "Base36",
    }

    @staticmethod
    def to_decimal(value: str, base: int) -> int:
        """Convert a string in given base to decimal integer."""
        value = value.strip().upper()
        prefix_map = {"0B": 2, "0O": 8, "0X": 16}
        for pfx, b in prefix_map.items():
            if value.startswith(pfx):
                base = b
                value = value[len(pfx):]
        if base < 2 or base > 36:
            raise ValueError(f"Base must be between 2 and 36, got {base}")
        valid_chars = BaseConverter.DIGITS[:base]
        for c in value:
            if c not in valid_chars:
                raise ValueError(f"'{c}' is invalid in base {base}")
        result = 0
        for c in value:
            result = result * base + BaseConverter.DIGITS.index(c)
        return result

    @staticmethod
    def from_decimal(value: int, base: int) -> str:
        """Convert a decimal integer to a string in given base."""
        if base < 2 or base > 36:
            raise ValueError(f"Base must be between 2 and 36, got {base}")
        if value == 0:
            return "0"
        is_neg = value < 0
        value = abs(value)
        chars = []
        while value > 0:
            chars.append(BaseConverter.DIGITS[value % base])
            value //= base
        result = "".join(reversed(chars))
        return "-" + result if is_neg else result

    @staticmethod
    def convert(value: str, from_base: int, to_base: int) -> str:
        """Convert a value from one base to another."""
        dec = BaseConverter.to_decimal(value, from_base)
        return BaseConverter.from_decimal(dec, to_base)

    @staticmethod
    def convert_all(value: str, from_base: int) -> dict:
        """Convert a value to all common bases."""
        dec = BaseConverter.to_decimal(value, from_base)
        return {
            "original": f"{value} (base {from_base})",
            "decimal": str(dec),
            "binary": BaseConverter.from_decimal(dec, 2),
            "octal": BaseConverter.from_decimal(dec, 8),
            "hexadecimal": BaseConverter.from_decimal(dec, 16),
            "base32": BaseConverter.from_decimal(dec, 32),
            "base36": BaseConverter.from_decimal(dec, 36),
        }


class ColorConverter:
    """Convert between HEX, RGB, HSL color formats."""

    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        hex_color = hex_color.lstrip("#")
        if len(hex_color) == 3:
            hex_color = "".join(c * 2 for c in hex_color)
        if len(hex_color) != 6:
            raise ValueError("Invalid hex color")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return (r, g, b)

    @staticmethod
    def rgb_to_hex(r: int, g: int, b: int) -> str:
        for v in (r, g, b):
            if not 0 <= v <= 255:
                raise ValueError(f"RGB values must be 0-255, got {v}")
        return f"#{r:02X}{g:02X}{b:02X}"

    @staticmethod
    def rgb_to_hsl(r: int, g: int, b: int) -> Tuple[int, int, int]:
        r, g, b = r / 255, g / 255, b / 255
        mx, mn = max(r, g, b), min(r, g, b)
        l = (mx + mn) / 2
        if mx == mn:
            h = s = 0
        else:
            d = mx - mn
            s = d / (2 - mx - mn) if l > 0.5 else d / (mx + mn)
            if mx == r:
                h = ((g - b) / d + (6 if g < b else 0)) / 6
            elif mx == g:
                h = ((b - r) / d + 2) / 6
            else:
                h = ((r - g) / d + 4) / 6
        return (round(h * 360), round(s * 100), round(l * 100))

    @staticmethod
    def hsl_to_rgb(h: int, s: int, l: int) -> Tuple[int, int, int]:
        s, l = s / 100, l / 100
        c = (1 - abs(2 * l - 1)) * s
        x = c * (1 - abs((h / 60) % 2 - 1))
        m = l - c / 2
        if h < 60:
            r1, g1, b1 = c, x, 0
        elif h < 120:
            r1, g1, b1 = x, c, 0
        elif h < 180:
            r1, g1, b1 = 0, c, x
        elif h < 240:
            r1, g1, b1 = 0, x, c
        elif h < 300:
            r1, g1, b1 = x, 0, c
        else:
            r1, g1, b1 = c, 0, x
        return (round((r1 + m) * 255), round((g1 + m) * 255), round((b1 + m) * 255))

    @staticmethod
    def convert_all(hex_color: str) -> dict:
        r, g, b = ColorConverter.hex_to_rgb(hex_color)
        h, s, l = ColorConverter.rgb_to_hsl(r, g, b)
        return {
            "hex": f"#{r:02X}{g:02X}{b:02X}",
            "rgb": f"rgb({r}, {g}, {b})",
            "hsl": f"hsl({h}, {s}%, {l}%)",
            "rgb_tuple": (r, g, b),
            "hsl_tuple": (h, s, l),
        }


class BitwiseOps:
    """Perform bitwise operations with visual binary representation."""

    @staticmethod
    def to_bin_str(n: int, bits: int = 8) -> str:
        if n < 0:
            n = (1 << bits) + n
        return format(n, f'0{bits}b')

    @staticmethod
    def and_op(a: int, b: int, bits: int = 8) -> dict:
        r = a & b
        return {
            "operation": "AND",
            "a": BitwiseOps.to_bin_str(a, bits),
            "b": BitwiseOps.to_bin_str(b, bits),
            "result": BitwiseOps.to_bin_str(r, bits),
            "decimal": r,
        }

    @staticmethod
    def or_op(a: int, b: int, bits: int = 8) -> dict:
        r = a | b
        return {
            "operation": "OR",
            "a": BitwiseOps.to_bin_str(a, bits),
            "b": BitwiseOps.to_bin_str(b, bits),
            "result": BitwiseOps.to_bin_str(r, bits),
            "decimal": r,
        }

    @staticmethod
    def xor_op(a: int, b: int, bits: int = 8) -> dict:
        r = a ^ b
        return {
            "operation": "XOR",
            "a": BitwiseOps.to_bin_str(a, bits),
            "b": BitwiseOps.to_bin_str(b, bits),
            "result": BitwiseOps.to_bin_str(r, bits),
            "decimal": r,
        }

    @staticmethod
    def not_op(a: int, bits: int = 8) -> dict:
        r = ~a & ((1 << bits) - 1)
        return {
            "operation": "NOT",
            "a": BitwiseOps.to_bin_str(a, bits),
            "result": BitwiseOps.to_bin_str(r, bits),
            "decimal": r,
        }

    @staticmethod
    def shift_left(a: int, n: int, bits: int = 8) -> dict:
        r = (a << n) & ((1 << bits) - 1)
        return {
            "operation": f"LEFT SHIFT by {n}",
            "a": BitwiseOps.to_bin_str(a, bits),
            "result": BitwiseOps.to_bin_str(r, bits),
            "decimal": r,
        }

    @staticmethod
    def shift_right(a: int, n: int, bits: int = 8) -> dict:
        r = a >> n
        return {
            "operation": f"RIGHT SHIFT by {n}",
            "a": BitwiseOps.to_bin_str(a, bits),
            "result": BitwiseOps.to_bin_str(r, bits),
            "decimal": r,
        }


def display_bitwise(result: dict):
    print(f"\n  {result['operation']}:")
    if "a" in result and "b" in result:
        print(f"    {result['a']}")
        print(f"  {result['operation']:^10s}")
        print(f"    {result['b']}")
        print(f"    {'-' * len(result['result'])}")
    else:
        print(f"    {result['a']}")
        print(f"  {result['operation']:^10s}")
        print(f"    {'-' * len(result['result'])}")
    print(f"    {result['result']}  =  {result['decimal']}")


def demo():
    print("=" * 60)
    print("  NUMBER BASE CONVERTER DEMO")
    print("=" * 60)

    print("\n--- Base Conversion (255 decimal to all bases) ---")
    result = BaseConverter.convert_all("255", 10)
    for k, v in result.items():
        print(f"  {k:>14}: {v}")

    print("\n--- Base Conversion (FF hex to all bases) ---")
    result = BaseConverter.convert_all("FF", 16)
    for k, v in result.items():
        print(f"  {k:>14}: {v}")

    print("\n--- Custom Base: 42 decimal in base 2 through 16 ---")
    for b in range(2, 17):
        name = BaseConverter.NAMES.get(b, f"Base {b}")
        print(f"  Base {b:>2} ({name:<14}): {BaseConverter.from_decimal(42, b)}")

    print("\n--- Color Conversion: #FF5733 ---")
    color = ColorConverter.convert_all("#FF5733")
    for k, v in color.items():
        print(f"  {k:>12}: {v}")

    print("\n--- Color Conversion: rgb(0, 128, 255) ---")
    hex_c = ColorConverter.rgb_to_hex(0, 128, 255)
    h, s, l = ColorConverter.rgb_to_hsl(0, 128, 255)
    print(f"  HEX: {hex_c}")
    print(f"  HSL: hsl({h}, {s}%, {l}%)")

    print("\n--- Bitwise Operations (170 AND 85) ---")
    display_bitwise(BitwiseOps.and_op(170, 85))
    display_bitwise(BitwiseOps.or_op(170, 85))
    display_bitwise(BitwiseOps.xor_op(170, 85))
    display_bitwise(BitwiseOps.not_op(170))
    display_bitwise(BitwiseOps.shift_left(5, 2))
    display_bitwise(BitwiseOps.shift_right(160, 3))

    print("\n--- Quick Conversions ---")
    print(f"  1010 binary = {BaseConverter.convert('1010', 2, 10)} decimal")
    print(f"  255 decimal = {BaseConverter.convert('255', 10, 16)} hex")
    print(f"  FF hex = {BaseConverter.convert('FF', 16, 2)} binary")
    print(f"  42 octal = {BaseConverter.convert('42', 8, 10)} decimal")


if __name__ == "__main__":
    demo()
