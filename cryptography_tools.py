#!/usr/bin/env python3
"""
Cryptography Tools Module
Classical ciphers and encoding tools: Caesar, Vigenere, Atbash,
ROT13, Rail Fence, Morse Code, Binary/Hex encoding, and more.
For educational purposes only - NOT for real encryption!
"""

import string
import base64
import hashlib
from typing import Tuple, Optional


class CaesarCipher:
    """Caesar cipher with customizable shift."""

    @staticmethod
    def encrypt(text: str, shift: int = 3) -> str:
        result = []
        for c in text:
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                result.append(chr((ord(c) - base + shift) % 26 + base))
            else:
                result.append(c)
        return ''.join(result)

    @staticmethod
    def decrypt(text: str, shift: int = 3) -> str:
        return CaesarCipher.encrypt(text, -shift)

    @staticmethod
    def brute_force(text: str) -> list:
        results = []
        for shift in range(26):
            decrypted = CaesarCipher.decrypt(text, shift)
            results.append((shift, decrypted))
        return results


class VigenereCipher:
    """Vigenere cipher with keyword."""

    @staticmethod
    def encrypt(text: str, keyword: str) -> str:
        keyword = keyword.lower()
        key = (keyword * ((len(text) // len(keyword)) + 1))[:len(text)]
        result = []
        for i, c in enumerate(text):
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                shift = ord(key[i]) - ord('a')
                result.append(chr((ord(c) - base + shift) % 26 + base))
            else:
                result.append(c)
                key = key[:i] + ' ' + key[i+1:]
        return ''.join(result)

    @staticmethod
    def decrypt(text: str, keyword: str) -> str:
        keyword = keyword.lower()
        key = (keyword * ((len(text) // len(keyword)) + 1))[:len(text)]
        result = []
        for i, c in enumerate(text):
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                shift = ord(key[i]) - ord('a')
                result.append(chr((ord(c) - base - shift) % 26 + base))
            else:
                result.append(c)
                key = key[:i] + ' ' + key[i+1:]
        return ''.join(result)


class AtbashCipher:
    """Atbash cipher - mirrors the alphabet."""

    @staticmethod
    def transform(text: str) -> str:
        result = []
        for c in text:
            if c.isupper():
                result.append(chr(ord('Z') - (ord(c) - ord('A'))))
            elif c.islower():
                result.append(chr(ord('z') - (ord(c) - ord('a'))))
            else:
                result.append(c)
        return ''.join(result)


class ROT13:
    """ROT13 - essentially Caesar cipher with shift 13."""
    @staticmethod
    def transform(text: str) -> str:
        return CaesarCipher.encrypt(text, 13)


class RailFenceCipher:
    """Rail Fence (Zigzag) cipher."""

    @staticmethod
    def encrypt(text: str, rails: int = 3) -> str:
        if rails <= 1 or rails >= len(text):
            return text
        fence = [[] for _ in range(rails)]
        rail = 0
        direction = 1
        for c in text:
            fence[rail].append(c)
            if rail == 0:
                direction = 1
            elif rail == rails - 1:
                direction = -1
            rail += direction
        return ''.join(''.join(row) for row in fence)

    @staticmethod
    def decrypt(text: str, rails: int = 3) -> str:
        if rails <= 1 or rails >= len(text):
            return text
        n = len(text)
        pattern = []
        rail = 0
        direction = 1
        for _ in range(n):
            pattern.append(rail)
            if rail == 0:
                direction = 1
            elif rail == rails - 1:
                direction = -1
            rail += direction
        lengths = [pattern.count(r) for r in range(rails)]
        fences = []
        idx = 0
        for length in lengths:
            fences.append(list(text[idx:idx + length]))
            idx += length
        indices = [0] * rails
        result = []
        for r in pattern:
            result.append(fences[r][indices[r]])
            indices[r] += 1
        return ''.join(result)


class MorseCode:
    """Morse code encoder/decoder."""

    MORSE_MAP = {
        'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
        'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
        'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
        'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
        'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--',
        'Z': '--..', '0': '-----', '1': '.----', '2': '..---',
        '3': '...--', '4': '....-', '5': '.....', '6': '-....',
        '7': '--...', '8': '---..', '9': '----.', '.': '.-.-.-',
        ',': '--..--', '?': '..--..', '!': '-.-.--', '/': '-..-.',
        '(': '-.--.', ')': '-.--.-', '&': '.-...', ':': '---...',
        ';': '-.-.-.', '=': '-...-', '+': '.-.-.', '-': '-....-',
        '_': '..--.-', '"': '.-..-.', '$': '...-..-', '@': '.--.-.',
        "'": '.----.',
    }
    REVERSE_MAP = {v: k for k, v in MORSE_MAP.items()}

    @staticmethod
    def encode(text: str) -> str:
        return ' / '.join(MorseCode.MORSE_MAP.get(c.upper(), '') for c in text if c != ' ')

    @staticmethod
    def decode(morse: str) -> str:
        words = morse.split(' / ')
        result = []
        for word in words:
            chars = word.split()
            decoded = ''.join(MorseCode.REVERSE_MAP.get(c, '?') for c in chars)
            result.append(decoded)
        return ' '.join(result)


class TextEncoder:
    """Encode/decode text in various formats."""

    @staticmethod
    def to_binary(text: str) -> str:
        return ' '.join(format(ord(c), '08b') for c in text)

    @staticmethod
    def from_binary(binary: str) -> str:
        return ''.join(chr(int(b, 2)) for b in binary.split())

    @staticmethod
    def to_hex(text: str) -> str:
        return ' '.join(format(ord(c), '02X') for c in text)

    @staticmethod
    def from_hex(hex_str: str) -> str:
        return ''.join(chr(int(h, 16)) for h in hex_str.split())

    @staticmethod
    def to_decimal(text: str) -> str:
        return ' '.join(str(ord(c)) for c in text)

    @staticmethod
    def from_decimal(dec_str: str) -> str:
        return ''.join(chr(int(d)) for d in dec_str.split())

    @staticmethod
    def to_base64(text: str) -> str:
        return base64.b64encode(text.encode()).decode()

    @staticmethod
    def from_base64(b64: str) -> str:
        return base64.b64decode(b64).decode()

    @staticmethod
    def to_reverse(text: str) -> str:
        return text[::-1]


class Hasher:
    """Generate hash digests of text."""

    @staticmethod
    def md5(text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()

    @staticmethod
    def sha1(text: str) -> str:
        return hashlib.sha1(text.encode()).hexdigest()

    @staticmethod
    def sha256(text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()

    @staticmethod
    def sha512(text: str) -> str:
        return hashlib.sha512(text.encode()).hexdigest()

    @staticmethod
    def all_hashes(text: str) -> dict:
        return {
            'MD5': Hasher.md5(text),
            'SHA-1': Hasher.sha1(text),
            'SHA-256': Hasher.sha256(text),
            'SHA-512': Hasher.sha512(text),
        }


class FrequencyAnalyzer:
    """Analyze letter frequency for cipher breaking."""

    ENGLISH_FREQ = {
        'E': 12.70, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97,
        'N': 6.75, 'S': 6.33, 'H': 6.09, 'R': 5.99, 'D': 4.25,
        'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41, 'W': 2.36,
        'F': 2.23, 'G': 2.02, 'Y': 1.97, 'P': 1.93, 'B': 1.29,
        'V': 0.98, 'K': 0.77, 'J': 0.15, 'X': 0.15, 'Q': 0.10,
        'Z': 0.07,
    }

    @staticmethod
    def analyze(text: str) -> dict:
        text = text.upper()
        total = sum(1 for c in text if c.isalpha())
        if total == 0:
            return {}
        freq = {}
        for c in string.ascii_uppercase:
            count = text.count(c)
            if count > 0:
                freq[c] = round((count / total) * 100, 2)
        return dict(sorted(freq.items(), key=lambda x: -x[1]))

    @staticmethod
    def chi_squared(text: str) -> dict:
        """Estimate Caesar shift using chi-squared test against English frequencies."""
        text = text.upper()
        total = sum(1 for c in text if c.isalpha())
        if total == 0:
            return {}
        results = []
        for shift in range(26):
            chi = 0
            for letter, expected_pct in FrequencyAnalyzer.ENGLISH_FREQ.items():
                shifted = chr((ord(letter) - ord('A') + shift) % 26 + ord('A'))
                observed = text.count(shifted)
                expected = (expected_pct / 100) * total
                if expected > 0:
                    chi += (observed - expected) ** 2 / expected
            results.append((shift, round(chi, 2)))
        results.sort(key=lambda x: x[1])
        best_shift = results[0][0]
        return {
            'best_shift': best_shift,
            'top_3': results[:3],
            'decrypted': CaesarCipher.decrypt(text, best_shift),
        }


def demo():
    print("=" * 60)
    print("  CRYPTOGRAPHY TOOLS DEMO")
    print("=" * 60)

    text = "Hello World"
    print(f"\n  Original: {text}")

    print(f"\n--- Caesar Cipher (shift=3) ---")
    enc = CaesarCipher.encrypt(text, 3)
    print(f"  Encrypted: {enc}")
    print(f"  Decrypted: {CaesarCipher.decrypt(enc, 3)}")

    print(f"\n--- Vigenere Cipher (key=SECRET) ---")
    enc = VigenereCipher.encrypt(text, "SECRET")
    print(f"  Encrypted: {enc}")
    print(f"  Decrypted: {VigenereCipher.decrypt(enc, 'SECRET')}")

    print(f"\n--- Atbash Cipher ---")
    print(f"  Transformed: {AtbashCipher.transform(text)}")

    print(f"\n--- ROT13 ---")
    print(f"  ROT13: {ROT13.transform(text)}")

    print(f"\n--- Rail Fence (3 rails) ---")
    enc = RailFenceCipher.encrypt(text, 3)
    print(f"  Encrypted: {enc}")
    print(f"  Decrypted: {RailFenceCipher.decrypt(enc, 3)}")

    print(f"\n--- Morse Code ---")
    morse = MorseCode.encode(text)
    print(f"  Encode: {morse}")
    print(f"  Decode: {MorseCode.decode(morse)}")

    print(f"\n--- Text Encoding ---")
    print(f"  Binary:  {TextEncoder.to_binary('Hi')}")
    print(f"  Hex:     {TextEncoder.to_hex('Hi')}")
    print(f"  Decimal: {TextEncoder.to_decimal('Hi')}")
    print(f"  Base64:  {TextEncoder.to_base64('Hi')}")
    print(f"  Reverse: {TextEncoder.to_reverse('Hi')}")

    print(f"\n--- Hash Functions ---")
    for algo, h in Hasher.all_hashes(text).items():
        print(f"  {algo:<8} {h}")

    print(f"\n--- Frequency Analysis (chi-squared Caesar break) ---")
    secret = CaesarCipher.encrypt("The quick brown fox jumps over the lazy dog", 7)
    print(f"  Ciphertext: {secret}")
    result = FrequencyAnalyzer.chi_squared(secret)
    print(f"  Detected shift: {result['best_shift']}")
    print(f"  Decrypted: {result['decrypted']}")


if __name__ == "__main__":
    demo()
