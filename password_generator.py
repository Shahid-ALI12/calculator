#!/usr/bin/env python3
"""
Password Generator Module
Generate secure passwords with customizable rules, strength analysis,
and beautiful terminal output. No external dependencies.
"""

import random
import string
import math
import time
from typing import List, Dict, Optional


class PasswordStrength:
    """Analyze password strength and provide feedback."""

    COMMON_PASSWORDS = {
        'password', '123456', '12345678', 'qwerty', 'abc123', 'monkey',
        'master', 'dragon', '111111', 'baseball', 'iloveyou', 'trustno1',
        'sunshine', 'princess', 'football', 'shadow', 'superman', 'michael',
        'password1', 'password123', 'letmein', 'admin', 'welcome', 'login',
    }

    @staticmethod
    def analyze(password: str) -> dict:
        length = len(password)
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in string.punctuation for c in password)
        char_types = sum([has_lower, has_upper, has_digit, has_special])
        unique_chars = len(set(password))
        unique_ratio = unique_chars / length if length > 0 else 0
        is_common = password.lower() in PasswordStrength.COMMON_PASSWORDS
        has_sequence = PasswordStrength._has_sequence(password)
        has_repeat = PasswordStrength._has_repeat(password)

        entropy = 0
        if length > 0:
            pool_size = 0
            if has_lower: pool_size += 26
            if has_upper: pool_size += 26
            if has_digit: pool_size += 10
            if has_special: pool_size += len(string.punctuation)
            if pool_size > 0:
                entropy = length * math.log2(pool_size)

        score = entropy * (1 - (0.3 if has_sequence else 0)) * (1 - (0.2 if has_repeat else 0)) * unique_ratio
        if is_common:
            score = min(score, 10)

        if is_common or length < 4:
            level, color, bar = "Very Weak", "\033[31m", 1
        elif score < 30:
            level, color, bar = "Weak", "\033[33m", 2
        elif score < 50:
            level, color, bar = "Fair", "\033[33m", 3
        elif score < 70:
            level, color, bar = "Strong", "\033[32m", 4
        else:
            level, color, bar = "Very Strong", "\033[32m", 5

        return {
            "score": round(score, 1),
            "level": level,
            "color": color,
            "bar": bar,
            "entropy": round(entropy, 1),
            "crack_time": PasswordStrength._crack_time(entropy),
            "length": length,
            "char_types": char_types,
            "unique_chars": unique_chars,
            "has_lower": has_lower,
            "has_upper": has_upper,
            "has_digit": has_digit,
            "has_special": has_special,
            "is_common": is_common,
            "has_sequence": has_sequence,
            "has_repeat": has_repeat,
        }

    @staticmethod
    def _has_sequence(password: str, length: int = 3) -> bool:
        for i in range(len(password) - length + 1):
            seq = password[i:i+length]
            if all(ord(seq[j+1]) - ord(seq[j]) == 1 for j in range(len(seq)-1)):
                return True
            if all(ord(seq[j]) - ord(seq[j+1]) == 1 for j in range(len(seq)-1)):
                return True
        return False

    @staticmethod
    def _has_repeat(password: str) -> bool:
        for i in range(len(password) - 2):
            if password[i] == password[i+1] == password[i+2]:
                return True
        return False

    @staticmethod
    def _crack_time(entropy: float) -> str:
        guesses_per_sec = 1e10
        total = 2 ** entropy
        seconds = total / guesses_per_sec
        if seconds < 0.001:
            return "Instant"
        if seconds < 60:
            return f"{seconds:.1f} seconds"
        if seconds < 3600:
            return f"{seconds/60:.1f} minutes"
        if seconds < 86400:
            return f"{seconds/3600:.1f} hours"
        if seconds < 31536000:
            return f"{seconds/86400:.0f} days"
        if seconds < 31536000 * 100:
            return f"{seconds/31536000:.0f} years"
        if seconds < 31536000 * 1e6:
            return f"{seconds/31536000:.0e} years"
        return "Centuries+"


class PasswordGenerator:
    """Generate passwords with various rules and patterns."""

    LOWER = string.ascii_lowercase
    UPPER = string.ascii_uppercase
    DIGITS = string.digits
    SPECIAL = string.punctuation
    ALL = LOWER + UPPER + DIGITS + SPECIAL
    AMBIGUOUS = 'O0Il1|`

    def __init__(self):
        self._last_passwords: List[str] = []

    def generate(
        self,
        length: int = 16,
        use_lower: bool = True,
        use_upper: bool = True,
        use_digits: bool = True,
        use_special: bool = True,
        exclude_ambiguous: bool = False,
        no_repeat: bool = False,
        count: int = 1,
    ) -> List[str]:
        """Generate one or more passwords."""
        pool = ''
        required = []
        if use_lower:
            chars = self.LOWER
            if exclude_ambiguous:
                chars = ''.join(c for c in chars if c not in self.AMBIGUOUS)
            pool += chars
            required.append(chars)
        if use_upper:
            chars = self.UPPER
            if exclude_ambiguous:
                chars = ''.join(c for c in chars if c not in self.AMBIGUOUS)
            pool += chars
            required.append(chars)
        if use_digits:
            chars = self.DIGITS
            if exclude_ambiguous:
                chars = ''.join(c for c in chars if c not in self.AMBIGUOUS)
            pool += chars
            required.append(chars)
        if use_special:
            pool += self.SPECIAL
            required.append(self.SPECIAL)

        if not pool:
            raise ValueError("At least one character type must be selected")
        if length < max(len(required), 1):
            raise ValueError(f"Length must be at least {max(len(required), 1)}")

        passwords = []
        for _ in range(count):
            pwd_chars = []
            for req in required:
                pwd_chars.append(random.choice(req))
            remaining = length - len(pwd_chars)
            pwd_chars.extend(random.choice(pool) for _ in range(remaining))
            random.shuffle(pwd_chars)
            password = ''.join(pwd_chars)
            if no_repeat:
                attempts = 0
                while PasswordStrength._has_repeat(password) and attempts < 50:
                    random.shuffle(pwd_chars)
                    password = ''.join(pwd_chars)
                    attempts += 1
            passwords.append(password)

        self._last_passwords = passwords
        return passwords

    def generate_passphrase(self, words: int = 4, separator: str = "-", capitalize: bool = False) -> str:
        """Generate a memorable passphrase from random words."""
        word_list = [
            "apple", "brave", "cloud", "dream", "eagle", "flame", "grace", "heart",
            "ivory", "jewel", "karma", "light", "magic", "noble", "ocean", "peace",
            "queen", "river", "storm", "tiger", "ultra", "vivid", "whale", "xenon",
            "youth", "zebra", "amber", "blaze", "crest", "drift", "ember", "frost",
            "globe", "haven", "index", "joker", "knack", "lunar", "maple", "nerve",
            "orbit", "pixel", "quest", "radar", "solar", "torch", "unity", "vault",
            "wrath", "pixel", "oasis", "raven", "sphinx", "vault", "wraith", "zephyr",
        ]
        chosen = random.sample(word_list, min(words, len(word_list)))
        if capitalize:
            chosen = [w.capitalize() for w in chosen]
        return separator.join(chosen)

    def generate_pin(self, length: int = 4) -> str:
        """Generate a numeric PIN."""
        return ''.join(random.choice(self.DIGITS) for _ in range(length))

    def last_analysis(self) -> List[dict]:
        return [PasswordStrength.analyze(p) for p in self._last_passwords]


class PasswordVisualizer:
    """Display password strength visually in the terminal."""

    RST = "\033[0m"
    BARS = [' ', '_', '\u2588']
    COLORS = ["\033[31m", "\033[33m", "\033[33m", "\033[32m", "\033[32m"]
    CHECK = "\033[32m\u2713\033[0m"
    CROSS = "\033[31m\u2717\033[0m"

    @staticmethod
    def display_strength(analysis: dict, password: str = ""):
        color = analysis['color']
        bar_count = analysis['bar']
        total = 5
        filled = '\u2588' * bar_count
        empty = '_' * (total - bar_count)
        bar_str = f"{color}[{filled}{empty}]{PasswordVisualizer.RST}"

        print(f"\n  {'=' * 40}")
        if password:
            masked = password[:3] + '*' * (len(password) - 6) + password[-3:] if len(password) > 6 else '*' * len(password)
            print(f"  Password:  {masked}")
        print(f"  Strength:  {color}{analysis['level']}{PasswordVisualizer.RST}  {bar_str}")
        print(f"  Entropy:   {analysis['entropy']} bits")
        print(f"  Crack:    ~{analysis['crack_time']}")
        print(f"  Length:    {analysis['length']} chars")
        print(f"  Unique:    {analysis['unique_chars']}/{analysis['length']} chars")
        print(f"  {'=' * 40}")

        checks = [
            ("Lowercase (a-z)", analysis['has_lower']),
            ("Uppercase (A-Z)", analysis['has_upper']),
            ("Digits (0-9)", analysis['has_digit']),
            ("Special (!@#$)", analysis['has_special']),
            ("No sequences", not analysis['has_sequence']),
            ("No repeats", not analysis['has_repeat']),
            ("Not common", not analysis['is_common']),
        ]
        print("  Checks:")
        for label, passed in checks:
            icon = PasswordVisualizer.CHECK if passed else PasswordVisualizer.CROSS
            print(f"    {icon}  {label}")

    @staticmethod
    def display_passwords(passwords: List[str], show: bool = False):
        print(f"\n  Generated {len(passwords)} password(s):")
        print(f"  {'-' * 45}")
        for i, pwd in enumerate(passwords, 1):
            if show:
                display = pwd
            else:
                display = pwd[:4] + '*' * max(len(pwd) - 8, 0) + pwd[-4:] if len(pwd) > 8 else '*' * len(pwd)
            analysis = PasswordStrength.analyze(pwd)
            color = analysis['color']
            print(f"  {i}. {display}")
            print(f"     {color}{analysis['level']} ({analysis['entropy']} bits, ~{analysis['crack_time']}){PasswordVisualizer.RST}")


def demo():
    print("=" * 55)
    print("  PASSWORD GENERATOR DEMO")
    print("=" * 55)

    gen = PasswordGenerator()

    print("\n--- Strong Passwords (16 chars) ---")
    pwds = gen.generate(length=16, count=3)
    PasswordVisualizer.display_passwords(pwds, show=True)

    print("\n--- Password Without Special Chars (12 chars) ---")
    pwds = gen.generate(length=12, use_special=False, count=2)
    PasswordVisualizer.display_passwords(pwds, show=True)

    print("\n--- PIN Codes ---")
    for _ in range(3):
        print(f"  {gen.generate_pin(4)}")

    print("\n--- Passphrases ---")
    for _ in range(3):
        print(f"  {gen.generate_passphrase(4, '-')}")
        print(f"  {gen.generate_passphrase(3, '.', capitalize=True)}")

    print("\n--- Strength Analysis ---")
    test_passwords = [
        "password", "P@ssw0rd!", "MyV3ry$ecureP@ss",
        "12345678", "aB3$xY9*",
    ]
    for pwd in test_passwords:
        analysis = PasswordStrength.analyze(pwd)
        PasswordVisualizer.display_strength(analysis, pwd)


if __name__ == "main__":
    demo()
