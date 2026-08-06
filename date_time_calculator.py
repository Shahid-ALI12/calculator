#!/usr/bin/env python3
"""
Date & Time Calculator
Calculate date differences, age, day of week, add/subtract dates,
leap year checks, timezone offsets, and a visual calendar.
"""

import calendar
from datetime import datetime, timedelta, date
from typing import Tuple, Optional, List, Dict


MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class DateCalc:
    """Date and time calculations."""

    @staticmethod
    def is_leap_year(year: int) -> bool:
        return calendar.isleap(year)

    @staticmethod
    def days_in_month(year: int, month: int) -> int:
        return calendar.monthrange(year, month)[1]

    @staticmethod
    def days_in_year(year: int) -> int:
        return 366 if DateCalc.is_leap_year(year) else 365

    @staticmethod
    def day_of_week(year: int, month: int, day: int) -> str:
        return DAYS[calendar.weekday(year, month, day)]

    @staticmethod
    def is_weekend(year: int, month: int, day: int) -> bool:
        return calendar.weekday(year, month, day) >= 5

    @staticmethod
    def date_diff(d1: date, d2: date) -> dict:
        delta = abs(d2 - d1)
        return {
            "days": delta.days,
            "weeks": delta.days // 7,
            "remaining_days": delta.days % 7,
            "months": 0,
            "years": 0,
            "total_hours": delta.days * 24,
            "total_minutes": delta.days * 24 * 60,
            "total_seconds": delta.days * 86400,
        }

    @staticmethod
    def human_date_diff(d1: date, d2: date) -> str:
        delta = abs(d2 - d1)
        years = delta.days // 365
        rem = delta.days % 365
        months = rem // 30
        days = rem % 30
        parts = []
        if years: parts.append(f"{years} year{'s' if years != 1 else ''}")
        if months: parts.append(f"{months} month{'s' if months != 1 else ''}")
        if days: parts.append(f"{days} day{'s' if days != 1 else ''}")
        return ", ".join(parts) if parts else "0 days"

    @staticmethod
    def add_days(d: date, days: int) -> date:
        return d + timedelta(days=days)

    @staticmethod
    def add_months(d: date, months: int) -> date:
        new_month = d.month + months
        new_year = d.year + (new_month - 1) // 12
        new_month = (new_month - 1) % 12 + 1
        max_day = calendar.monthrange(new_year, new_month)[1]
        return date(new_year, new_month, min(d.day, max_day))

    @staticmethod
    def add_years(d: date, years: int) -> date:
        try:
            return d.replace(year=d.year + years)
        except ValueError:
            return date(d.year + years, 2, 28)

    @staticmethod
    def age(birth: date, reference: Optional[date] = None) -> dict:
        ref = reference or date.today()
        years = ref.year - birth.year
        if (ref.month, ref.day) < (birth.month, birth.day):
            years -= 1
        if years < 0:
            return {"years": 0, "months": 0, "days": 0, "total_days": 0, "born_on": DAYS[calendar.weekday(birth.year, birth.month, birth.day)]}
        temp = DateCalc.add_years(birth, years)
        months = 0
        while DateCalc.add_months(temp, 1) <= ref:
            temp = DateCalc.add_months(temp, 1)
            months += 1
            if months >= 12:
                break
        days = (ref - temp).days
        if days < 0:
            days = 0
        return {
            "years": years,
            "months": months,
            "days": days,
            "total_days": (ref - birth).days,
            "born_on": DAYS[calendar.weekday(birth.year, birth.month, birth.day)],
            "next_birthday_in": (DateCalc.add_years(birth, years + (1 if (ref.month, ref.day) >= (birth.month, birth.day) else 0)) - ref).days,
        }

    @staticmethod
    def calendar_month(year: int, month: int, highlight_day: int = 0) -> str:
        cal = calendar.TextCalendar()
        lines = cal.formatmonth(year, month).split('\n')
        if highlight_day and 1 <= highlight_day <= calendar.monthrange(year, month)[1]:
            new_lines = []
            for line in lines:
                if str(highlight_day).rjust(2) in line:
                    line = line.replace(str(highlight_day).rjust(2), f">>{highlight_day}<<")
                new_lines.append(line)
            lines = new_lines
        header = f"  {MONTHS[month-1]} {year}"
        return '\n'.join(lines)

    @staticmethod
    def calendar_year(year: int) -> str:
        return calendar.TextCalendar().formatyear(year)

    @staticmethod
    def quarter(year: int, month: int) -> int:
        return (month - 1) // 3 + 1

    @staticmethod
    def week_number(year: int, month: int, day: int) -> int:
        return date(year, month, day).isocalendar()[1]

    @staticmethod
    def unix_to_date(timestamp: int) -> str:
        return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def date_to_unix(year: int, month: int, day: int, hour: int = 0, minute: int = 0) -> int:
        return int(datetime(year, month, day, hour, minute).timestamp())

    @staticmethod
    def easter(year: int) -> date:
        a = year % 19
        b = year // 100
        c = year % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        l = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * l) // 451
        month = (h + l - 7 * m + 114) // 31
        day = ((h + l - 7 * m + 114) % 31) + 1
        return date(year, month, day)


def demo():
    print("=" * 55)
    print("  DATE & TIME CALCULATOR DEMO")
    print("=" * 55)

    print(f"\n--- Leap Year Check ---")
    for y in [2000, 2023, 2024, 1900, 2100]:
        print(f"  {y}: {'Leap' if DateCalc.is_leap_year(y) else 'Common'} year ({DateCalc.days_in_year(y)} days)")

    print(f"\n--- Day of Week ---")
    dates = [(2024, 8, 15), (2001, 9, 11), (1969, 7, 20), (1947, 8, 14)]
    for y, m, d in dates:
        print(f"  {y}-{m:02d}-{d:02d}: {DateCalc.day_of_week(y, m, d)}")

    d1 = date(2000, 1, 1)
    d2 = date(2024, 8, 6)
    print(f"\n--- Date Difference: {d1} to {d2} ---")
    diff = DateCalc.date_diff(d1, d2)
    print(f"  {DateCalc.human_date_diff(d1, d2)}")
    print(f"  Total: {diff['days']} days, {diff['weeks']} weeks")
    print(f"  Hours: {diff['total_hours']:,}")

    print(f"\n--- Age Calculator ---")
    bday = date(2000, 1, 15)
    age_info = DateCalc.age(bday)
    print(f"  Born: {bday} ({age_info['born_on']})")
    print(f"  Age: {age_info['years']}y {age_info['months']}m {age_info['days']}d")
    print(f"  Lived {age_info['total_days']:,} days")
    print(f"  Next birthday in {age_info['next_birthday_in']} days")

    print(f"\n--- Calendar August 2024 (15th highlighted) ---")
    print(DateCalc.calendar_month(2024, 8, 15))

    print(f"\n--- Easter Dates ---")
    for y in [2024, 2025, 2026]:
        e = DateCalc.easter(y)
        print(f"  Easter {y}: {e} ({DateCalc.day_of_week(e.year, e.month, e.day)})")

    print(f"\n--- Date Math ---")
    d = date(2024, 8, 6)
    print(f"  {d} + 100 days = {DateCalc.add_days(d, 100)}")
    print(f"  {d} + 3 months = {DateCalc.add_months(d, 3)}")
    print(f"  {d} + 1 year = {DateCalc.add_years(d, 1)}")
    print(f"  Week #{DateCalc.week_number(2024, 8, 6)} of 2024")
    print(f"  Quarter: Q{DateCalc.quarter(2024, 8)}")
    print(f"  Unix 1000000000 = {DateCalc.unix_to_date(1000000000)}")


if __name__ == "__main__":
    demo()
