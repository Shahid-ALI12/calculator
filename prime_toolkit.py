#!/usr/bin/env python3
"""
Prime Number Toolkit
Complete toolkit for prime numbers: generation, testing, factorization,
Goldbach conjecture, prime gaps, twin primes, and visual displays.
"""

import math
import random
from typing import List, Tuple, Dict, Optional, Generator
from collections import defaultdict


class PrimeToolkit:
    """All things prime numbers."""

    @staticmethod
    def is_prime_trial(n: int) -> bool:
        """Trial division primality test."""
        if n < 2: return False
        if n < 4: return True
        if n % 2 == 0 or n % 3 == 0: return False
        for i in range(5, int(math.isqrt(n)) + 1, 6):
            if n % i == 0 or n % (i + 2) == 0:
                return False
        return True

    @staticmethod
    def is_prime_miller_rabin(n: int, k: int = 5) -> bool:
        """Miller-Rabin probabilistic primality test."""
        if n < 2: return False
        if n < 4: return True
        if n % 2 == 0: return False
        r, d = 0, n - 1
        while d % 2 == 0:
            r += 1
            d //= 2
        for _ in range(k):
            a = random.randrange(2, n - 1)
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(r - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True

    @staticmethod
    def is_prime(n: int) -> bool:
        """Best primality test (deterministic for n < 3.3e24)."""
        if n < 2: return False
        small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
        for p in small_primes:
            if n == p: return True
            if n % p == 0: return False
        return PrimeToolkit.is_prime_miller_rabin(n, 10)

    @staticmethod
    def sieve(n: int) -> List[int]:
        """Sieve of Eratosthenes - all primes up to n."""
        if n < 2: return []
        is_p = [True] * (n + 1)
        is_p[0] = is_p[1] = False
        for i in range(2, int(math.isqrt(n)) + 1):
            if is_p[i]:
                for j in range(i*i, n + 1, i):
                    is_p[j] = False
        return [i for i in range(2, n + 1) if is_p[i]]

    @staticmethod
    def segmented_sieve(n: int) -> List[int]:
        """Segmented sieve for very large ranges."""
        if n < 2: return []
        limit = int(math.isqrt(n)) + 1
        base_primes = PrimeToolkit.sieve(limit)
        is_p = [True] * (n - limit + 1)
        for p in base_primes:
            start = max(p * p, ((limit + p - 1) // p) * p)
            for j in range(start, n + 1, p):
                is_p[j - limit] = False
        return base_primes + [i + limit for i in range(len(is_p)) if is_p[i]]

    @staticmethod
    def next_prime(n: int) -> int:
        """Find the next prime >= n."""
        if n <= 2: return 2
        n = n + 1 if n % 2 == 0 else n
        while not PrimeToolkit.is_prime(n):
            n += 2
        return n

    @staticmethod
    def prev_prime(n: int) -> Optional[int]:
        """Find the previous prime <= n."""
        if n < 2: return None
        if n == 2: return 2
        n = n - 1 if n % 2 == 0 else n
        while n >= 2 and not PrimeToolkit.is_prime(n):
            n -= 2
        return n if n >= 2 else None

    @staticmethod
    def prime_factors(n: int) -> Dict[int, int]:
        """Prime factorization: returns {prime: exponent}."""
        if n < 2:
            return {}
        factors = defaultdict(int)
        for p in [2, 3]:
            while n % p == 0:
                factors[p] += 1
                n //= p
        i = 5
        while i * i <= n:
            while n % i == 0:
                factors[i] += 1
                n //= i
            i += 2
            if i * i > n:
                break
            while n % (i + 2) == 0:
                factors[i + 2] += 1
                n //= (i + 2)
            i += 4
        if n > 1:
            factors[n] += 1
        return dict(factors)

    @staticmethod
    def factorize_str(n: int) -> str:
        """Pretty string of factorization."""
        factors = PrimeToolkit.prime_factors(n)
        if not factors:
            return str(n)
        parts = []
        for p, e in sorted(factors.items()):
            if e == 1:
                parts.append(str(p))
            else:
                parts.append(f"{p}^{e}")
        return " x ".join(parts)

    @staticmethod
    def divisors(n: int) -> List[int]:
        """Return all divisors of n."""
        divs = set()
        for i in range(1, int(math.isqrt(n)) + 1):
            if n % i == 0:
                divs.add(i)
                divs.add(n // i)
        return sorted(divs)

    @staticmethod
    def euler_totient(n: int) -> int:
        """Euler's totient function - count of numbers coprime to n."""
        if n <= 0: return 0
        result = n
        factors = PrimeToolkit.prime_factors(n)
        for p in factors:
            result -= result // p
        return result

    @staticmethod
    def goldbach(n: int) -> Optional[Tuple[int, int]]:
        """Goldbach conjecture: express even n as sum of two primes."""
        if n < 4 or n % 2 != 0:
            return None
        for p in range(2, n // 2 + 1):
            if PrimeToolkit.is_prime(p) and PrimeToolkit.is_prime(n - p):
                return (p, n - p)
        return None

    @staticmethod
    def twin_primes(limit: int) -> List[Tuple[int, int]]:
        """Find all twin prime pairs up to limit."""
        primes = set(PrimeToolkit.sieve(limit + 1))
        return [(p, p + 2) for p in sorted(primes) if p + 2 in primes]

    @staticmethod
    def prime_gaps(limit: int) -> List[Tuple[int, int, int]]:
        """Find prime gaps up to limit. Returns [(p1, p2, gap), ...]"""
        primes = PrimeToolkit.sieve(limit)
        return [(primes[i], primes[i+1], primes[i+1] - primes[i]) for i in range(len(primes) - 1)]

    @staticmethod
    def nth_prime(n: int) -> int:
        """Find the nth prime (1-indexed)."""
        if n == 1: return 2
        if n == 2: return 3
        upper = max(15, int(n * (math.log(n) + math.log(math.log(n)))))
        while True:
            primes = PrimeToolkit.sieve(upper)
            if len(primes) >= n:
                return primes[n - 1]
            upper *= 2

    @staticmethod
    def prime_count(n: int) -> int:
        """Count primes up to n (pi function)."""
        return len(PrimeToolkit.sieve(n))

    @staticmethod
    def is_palindrome_prime(n: int) -> bool:
        """Check if n is both prime and a palindrome."""
        s = str(n)
        return s == s[::-1] and PrimeToolkit.is_prime(n)

    @staticmethod
    def fibonacci_primes(limit: int) -> List[int]:
        """Find all Fibonacci numbers that are also prime, up to limit."""
        fibs = []
        a, b = 1, 1
        while b <= limit:
            if b > 1 and PrimeToolkit.is_prime(b):
                fibs.append(b)
            a, b = b, a + b
        return fibs

    @staticmethod
    def prime_spiral(size: int = 41) -> str:
        """Generate Ulam spiral as ASCII art (size should be odd)."""
        if size % 2 == 0:
            size += 1
        grid = [[0] * size for _ in range(size)]
        cx, cy = size // 2, size // 2
        x, y, dx, dy = cx, cy, 1, 0
        steps, step_count, turn_count = 1, 0, 0
        for num in range(1, size * size + 1):
            grid[y][x] = num
            x += dx
            y += dy
            step_count += 1
            if step_count >= steps:
                step_count = 0
                dx, dy = -dy, dx
                turn_count += 1
                if turn_count % 2 == 0:
                    steps += 1
        lines = []
        for row in grid:
            line = ""
            for num in row:
                if num > 0 and PrimeToolkit.is_prime_trial(num):
                    line += "##"
                else:
                    line += "  "
            lines.append(line)
        return "\n".join(lines)


def demo():
    print("=" * 60)
    print("  PRIME NUMBER TOOLKIT DEMO")
    print("=" * 60)

    print("\n--- First 25 primes ---")
    print(f"  {PrimeToolkit.sieve(100)[:25]}")

    print("\n--- Is 997 prime? ---")
    print(f"  Trial: {PrimeToolkit.is_prime_trial(997)}")
    print(f"  Miller-Rabin: {PrimeToolkit.is_prime_miller_rabin(997)}")

    print("\n--- Prime factorization ---")
    for n in [12, 60, 97, 360, 1024, 9973]:
        print(f"  {n:>6} = {PrimeToolkit.factorize_str(n)}")

    print("\n--- Divisors of 60 ---")
    print(f"  {PrimeToolkit.divisors(60)}")

    print("\n--- Euler's Totient ---")
    for n in [1, 7, 10, 12, 36, 100]:
        print(f"  phi({n:>3}) = {PrimeToolkit.euler_totient(n)}")

    print("\n--- Goldbach Conjecture ---")
    for n in [4, 10, 50, 100, 998]:
        result = PrimeToolkit.goldbach(n)
        if result:
            print(f"  {n} = {result[0]} + {result[1]}")

    print("\n--- Twin Primes up to 50 ---")
    print(f"  {PrimeToolkit.twin_primes(50)}")

    print("\n--- Nth prime ---")
    for n in [1, 10, 100, 1000]:
        print(f"  Prime #{n:>4} = {PrimeToolkit.nth_prime(n)}")

    print("\n--- Palindrome Primes up to 200 ---")
    pp = [n for n in range(2, 200) if PrimeToolkit.is_palindrome_prime(n)]
    print(f"  {pp}")

    print("\n--- Fibonacci Primes ---")
    print(f"  {PrimeToolkit.fibonacci_primes(100000)}")

    print("\n--- Prime Gap (largest under 100) ---")
    gaps = PrimeToolkit.prime_gaps(100)
    biggest = max(gaps, key=lambda g: g[2])
    print(f"  Biggest gap: {biggest[0]} to {biggest[1]}, gap = {biggest[2]}")

    print("\n--- Ulam Spiral (21x21, # = prime) ---")
    print(PrimeToolkit.prime_spiral(21))


if __name__ == "__main__":
    demo()
