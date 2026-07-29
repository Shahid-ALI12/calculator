#!/usr/bin/env python3
"""
Unit Converter Module
A comprehensive unit converter supporting length, weight, temperature,
speed, data storage, time, area, volume, and pressure conversions.
Beautiful CLI output with ASCII formatting.
"""

import math
from typing import Dict, List, Tuple, Optional


class UnitConverter:
    """Convert between various units across multiple categories."""

    CATEGORIES = {
        "length": {
            "units": {
                "mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
                "inch": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344,
                "nm": 1e-9, "um": 1e-6, "ly": 9.461e15,
                "au": 1.496e11, "nmi": 1852.0,
            },
            "aliases": {
                "millimeter": "mm", "centimeter": "cm", "meter": "m", "kilometer": "km",
                "inch": "inch", "inches": "inch", "foot": "ft", "feet": "ft",
                "yard": "yd", "miles": "mi", "mile": "mi", "nanometer": "nm",
                "micrometer": "um", "lightyear": "ly", "nautical_mile": "nmi",
            },
        },
        "weight": {
            "units": {
                "mg": 0.001, "g": 1.0, "kg": 1000.0, "t": 1e6,
                "oz": 28.3495, "lb": 453.592, "st": 6350.29,
                "ton_us": 907185.0, "ton_uk": 1016047.0, "ct": 0.2,
            },
            "aliases": {
                "milligram": "mg", "gram": "g", "kilogram": "kg", "tonne": "t",
                "ounce": "oz", "pound": "lb", "stone": "st",
                "carat": "ct", "us_ton": "ton_us", "uk_ton": "ton_uk",
            },
        },
        "temperature": {
            "special": True,
        },
        "speed": {
            "units": {
                "m/s": 1.0, "km/h": 0.277778, "mph": 0.44704,
                "kn": 0.514444, "ft/s": 0.3048, "mach": 343.0, "c": 299792458.0,
            },
            "aliases": {
                "kph": "km/h", "knot": "kn", "knots": "kn",
                "fps": "ft/s", "miles_per_hour": "mph",
            },
        },
        "data": {
            "units": {
                "bit": 1, "B": 8, "KB": 8192, "MB": 8388608,
                "GB": 8589934592, "TB": 8796093022208, "PB": 9007199254740992,
                "KiB": 8192, "MiB": 8388608, "GiB": 8589934592, "TiB": 8796093022208,
            },
            "aliases": {
                "byte": "B", "kilobyte": "KB", "megabyte": "MB",
                "gigabyte": "GB", "terabyte": "TB", "petabyte": "PB",
            },
        },
        "time": {
            "units": {
                "ns": 1e-9, "us": 1e-6, "ms": 0.001, "s": 1.0,
                "min": 60.0, "hr": 3600.0, "day": 86400.0,
                "week": 604800.0, "month": 2592000.0, "year": 31536000.0,
            },
            "aliases": {
                "nanosecond": "ns", "microsecond": "us", "millisecond": "ms",
                "second": "s", "minute": "min", "hour": "hr",
                "hours": "hr", "days": "day", "weeks": "week",
                "months": "month", "years": "year",
            },
        },
        "area": {
            "units": {
                "mm2": 1e-6, "cm2": 1e-4, "m2": 1.0, "km2": 1e6,
                "in2": 6.4516e-4, "ft2": 0.092903, "yd2": 0.836127,
                "ac": 4046.86, "ha": 10000.0, "mi2": 2.59e6,
            },
            "aliases": {
                "sq_mm": "mm2", "sq_cm": "cm2", "sq_m": "m2", "sq_km": "km2",
                "sq_in": "in2", "sq_ft": "ft2", "sq_yd": "yd2", "sq_mi": "mi2",
                "acre": "ac", "hectare": "ha",
            },
        },
        "volume": {
            "units": {
                "ml": 1e-6, "L": 0.001, "m3": 1.0, "cm3": 1e-6,
                "in3": 1.6387e-5, "ft3": 0.028317, "gal_us": 0.003785,
                "gal_uk": 0.004546, "cup": 0.00024, "tbsp": 0.000015,
                "tsp": 0.000005,
            },
            "aliases": {
                "liter": "L", "litre": "L", "milliliter": "ml",
                "gallon": "gal_us", "gallon_uk": "gal_uk",
                "cubic_meter": "m3", "cubic_feet": "ft3",
                "tablespoon": "tbsp", "teaspoon": "tsp",
            },
        },
        "pressure": {
            "units": {
                "Pa": 1.0, "kPa": 1000.0, "MPa": 1e6, "bar": 1e5,
                "atm": 101325.0, "psi": 6894.76, "mmHg": 133.322,
                "torr": 133.322, "inHg": 3386.39,
            },
            "aliases": {
                "pascal": "Pa", "kilopascal": "kPa", "megapascal": "MPa",
                "atmosphere": "atm", "pounds_per_sq_inch": "psi",
            },
        },
    }

    @staticmethod
    def convert(value: float, from_unit: str, to_unit: str) -> float:
        """Convert a value from one unit to another."""
        from_unit = from_unit.strip().lower()
        to_unit = to_unit.strip().lower()

        for cat_name, cat_data in UnitConverter.CATEGORIES.items():
            if cat_data.get("special"):
                continue
            units = cat_data["units"]
            aliases = cat_data.get("aliases", {})
            fu = aliases.get(from_unit, from_unit)
            tu = aliases.get(to_unit, to_unit)
            if fu in units and tu in units:
                base = value * units[fu]
                return base / units[tu]

        if {from_unit, to_unit} <= {"c", "f", "k", "celsius", "fahrenheit", "kelvin"}:
            fu = {"celsius": "c", "fahrenheit": "f"}.get(from_unit, from_unit)
            tu = {"celsius": "c", "fahrenheit": "f"}.get(to_unit, to_unit)
            return UnitConverter._convert_temp(value, fu, tu)

        raise ValueError(
            f"Unknown or incompatible units: '{from_unit}' -> '{to_unit}'"
        )

    @staticmethod
    def _convert_temp(value, from_u, to_u):
        if from_u == to_u:
            return value
        c = None
        if from_u == "c":
            c = value
        elif from_u == "f":
            c = (value - 32) * 5 / 9
        elif from_u == "k":
            c = value - 273.15
        if to_u == "c":
            return c
        elif to_u == "f":
            return c * 9 / 5 + 32
        elif to_u == "k":
            return c + 273.15
        raise ValueError(f"Unknown temperature unit: {to_u}")

    @staticmethod
    def convert_all(value: float, from_unit: str, category: str) -> Dict[str, float]:
        """Convert a value to all units in a category."""
        category = category.strip().lower()
        cat_data = UnitConverter.CATEGORIES.get(category)
        if not cat_data:
            raise ValueError(f"Unknown category: '{category}'. Use: {list(UnitConverter.CATEGORIES.keys())}")
        if cat_data.get("special"):
            aliases = {"celsius": "c", "fahrenheit": "f", "kelvin": "k"}
            fu = aliases.get(from_unit.strip().lower(), from_unit.strip().lower())
            if category == "temperature":
                results = {}
                for u in ["c", "f", "k"]:
                    results[u] = UnitConverter._convert_temp(value, fu, u)
                return results

        units = cat_data["units"]
        aliases = cat_data.get("aliases", {})
        fu = aliases.get(from_unit.strip().lower(), from_unit.strip().lower())
        if fu not in units:
            raise ValueError(f"Unit '{from_unit}' not in '{category}'. Available: {list(units.keys())}")

        base = value * units[fu]
        return {u: base / factor for u, factor in units.items()}

    @staticmethod
    def list_categories() -> List[str]:
        return list(UnitConverter.CATEGORIES.keys())

    @staticmethod
    def list_units(category: str) -> List[str]:
        cat = UnitConverter.CATEGORIES.get(category.strip().lower())
        if not cat:
            return []
        if cat.get("special"):
            return ["C", "F", "K"]
        return list(cat["units"].keys())

    @staticmethod
    def format_result(value: float) -> str:
        if value == 0:
            return "0"
        abs_v = abs(value)
        if abs_v >= 1e12 or (abs_v < 1e-6 and abs_v > 0):
            return f"{value:.6e}"
        if abs_v >= 1000:
            return f"{value:,.4f}"
        if abs_v >= 1:
            return f"{value:.6f}"
        return f"{value:.8f}"


def display_table(value, from_unit, category):
    results = UnitConverter.convert_all(value, from_unit, category)
    if category == "temperature":
        names = {"c": "Celsius", "f": "Fahrenheit", "k": "Kelvin"}
        print(f"\n  Temperature Conversions for {value} {from_unit}:")
        print(f"  {'=' * 48}")
        for u, v in results.items():
            print(f"  {names.get(u, u):>12}  {UnitConverter.format_result(v):>30}")
    else:
        cat_data = UnitConverter.CATEGORIES[category]
        all_units = list(cat_data["units"].keys())
        print(f"\n  {category.capitalize()} Conversions for {value} {from_unit}:")
        print(f"  {'=' * 48}")
        for u in all_units:
            print(f"  {u:>12}  {UnitConverter.format_result(results[u]):>30}")


def demo():
    print("=" * 55)
    print("  UNIT CONVERTER DEMO")
    print("=" * 55)

    display_table(100, "km", "length")
    display_table(70, "kg", "weight")
    display_table(98.6, "f", "temperature")
    display_table(120, "km/h", "speed")
    display_table(1, "TB", "data")
    display_table(365, "day", "time")
    display_table(1, "acre", "area")
    display_table(1, "gallon", "volume")
    display_table(1, "atm", "pressure")

    print("\n--- Quick Conversions ---")
    print(f"  5 miles = {UnitConverter.format_result(UnitConverter.convert(5, 'mi', 'km'))} km")
    print(f"  100C = {UnitConverter.format_result(UnitConverter.convert(100, 'c', 'f'))} F")
    print(f"  1 GB = {UnitConverter.format_result(UnitConverter.convert(1, 'GB', 'MB'))} MB")
    print(f"  60 mph = {UnitConverter.format_result(UnitConverter.convert(60, 'mph', 'km/h'))} km/h")


if __name__ == "__main__":
    demo()
