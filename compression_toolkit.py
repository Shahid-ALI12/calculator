#!/usr/bin/env python3
"""
Compression Toolkit
Visualize and implement data compression algorithms:
Run-Length Encoding, Huffman Coding, LZ77 concepts.
No external dependencies.
"""

import heapq
from collections import Counter, defaultdict
from typing import Dict, List, Tuple, Optional


class RunLengthEncoding:
    """Run-Length Encoding: compress repeated characters."""

    @staticmethod
    def encode(data: str) -> str:
        if not data:
            return ''
        result = []
        count = 1
        for i in range(1, len(data)):
            if data[i] == data[i - 1]:
                count += 1
            else:
                result.append(f'{count}{data[i-1]}')
                count = 1
        result.append(f'{count}{data[-1]}')
        return ''.join(result)

    @staticmethod
    def decode(data: str) -> str:
        result = []
        i = 0
        while i < len(data):
            num = ''
            while i < len(data) and data[i].isdigit():
                num += data[i]
                i += 1
            if i < len(data):
                result.append(data[i] * int(num))
                i += 1
        return ''.join(result)

    @staticmethod
    def visualize(data: str) -> str:
        encoded = RunLengthEncoding.encode(data)
        lines = [f'  Original:   "{data}" ({len(data)} chars)']
        lines.append(f'  Encoded:    "{encoded}" ({len(encoded)} chars)')
        ratio = (1 - len(encoded) / max(len(data), 1)) * 100
        lines.append(f'  Compression: {ratio:.1f}%')
        return '\n'.join(lines)


class HuffmanNode:
    """Node for Huffman tree."""
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq

    def __repr__(self):
        return f'HuffmanNode({self.char!r}, {self.freq})'


class HuffmanCoding:
    """Huffman Coding: variable-length prefix-free codes."""

    def __init__(self):
        self.codes: Dict[str, str] = {}
        self.tree: Optional[HuffmanNode] = None
        self.original_size = 0
        self.compressed_size = 0

    def build(self, data: str):
        if not data:
            return
        freq = Counter(data)
        self.original_size = len(data) * 8
        heap = [HuffmanNode(char=c, freq=f) for c, f in freq.items()]
        heapq.heapify(heap)
        while len(heap) > 1:
            left = heapq.heappop(heap)
            right = heapq.heappop(heap)
            merged = HuffmanNode(freq=left.freq + right.freq, left=left, right=right)
            heapq.heappush(heap, merged)
        self.tree = heap[0]
        self.codes = {}
        self._build_codes(self.tree, '')
        self.compressed_size = sum(len(self.codes[c]) * f for c, f in freq.items())

    def _build_codes(self, node: HuffmanNode, prefix: str):
        if node is None:
            return
        if node.char is not None:
            self.codes[node.char] = prefix or '0'
            return
        self._build_codes(node.left, prefix + '0')
        self._build_codes(node.right, prefix + '1')

    def encode(self, data: str) -> str:
        if not self.codes:
            self.build(data)
        return ''.join(self.codes[c] for c in data)

    def decode(self, bits: str) -> str:
        if not self.tree:
            return ''
        result = []
        node = self.tree
        for bit in bits:
            node = node.left if bit == '0' else node.right
            if node.char is not None:
                result.append(node.char)
                node = self.tree
        return ''.join(result)

    @property
    def compression_ratio(self) -> float:
        if self.original_size == 0:
            return 0
        return (1 - self.compressed_size / self.original_size) * 100

    @property
    def avg_code_length(self) -> float:
        if not self.codes:
            return 0
        return sum(len(c) for c in self.codes.values()) / len(self.codes)

    def code_table(self) -> str:
        lines = ['\n  Huffman Code Table:']
        lines.append(f'  {"Char":<8} {"Code":<12} {"Frequency":<10} {"Bits Saved":<10}')
        lines.append(f'  {"-"*40}')
        for char, code in sorted(self.codes.items(), key=lambda x: len(x[1])):
            saved = 8 - len(code)
            display = repr(char) if char == ' ' else char
            lines.append(f'  {display:<8} {code:<12} (8 -> {len(code)})  +{saved}')
        return '\n'.join(lines)

    def tree_ascii(self) -> str:
        if not self.tree:
            return '  (no tree)'
        lines = []
        def draw(node, prefix='', is_left=True):
            if node is None:
                return
            if node.right:
                draw(node.right, prefix + ('│   ' if is_left else '    '), False)
            label = f'{repr(node.char)}({node.freq})' if node.char else f'({node.freq})'
            connector = '└── ' if not is_left else '┌── '
            lines.append(prefix + connector + label)
            if node.left:
                draw(node.left, prefix + ('    ' if is_left else '│   '), True)
        draw(self.tree)
        return '\n'.join('  ' + l for l in lines)


class LZ77Simulator:
    """Simplified LZ77 compression visualization."""

    @staticmethod
    def compress(data: str, window_size: int = 10) -> List[Tuple[int, int, str]]:
        tokens = []
        i = 0
        while i < len(data):
            best_offset = 0
            best_length = 0
            search_start = max(0, i - window_size)
            window = data[search_start:i]
            for length in range(min(len(window), len(data) - i), 0, -1):
                pos = window.rfind(data[i:i + length])
                if pos != -1:
                    best_offset = i - (search_start + pos)
                    best_length = length
                    break
            next_char = data[i + best_length] if i + best_length < len(data) else ''
            tokens.append((best_offset, best_length, next_char))
            i += best_length + (1 if next_char else 0)
        return tokens

    @staticmethod
    def visualize(tokens: List[Tuple[int, int, str]]) -> str:
        lines = ['\n  LZ77 Tokens (offset, length, next_char):']
        lines.append(f'  {"#":<4} {"Offset":<8} {"Length":<8} {"Next":<6} {"Meaning":<30}')
        lines.append(f'  {"-"*60}')
        for i, (off, ln, ch) in enumerate(tokens):
            if off == 0 and ln == 0:
                meaning = f'Literal: \'{ch}\''
            elif ln == 0:
                meaning = f'Literal: \'{ch}\''
            else:
                meaning = f'Copy {ln} chars from {off} positions back'
            display_ch = repr(ch) if ch == ' ' else ch if ch else 'EOF'
            lines.append(f'  {i+1:<4} {off:<8} {ln:<8} {display_ch:<6} {meaning:<30}')
        return '\n'.join(lines)


class CompressionAnalyzer:
    """Compare compression methods."""

    @staticmethod
    def analyze(data: str) -> str:
        lines = ['=' * 55]
        lines.append('  COMPRESSION ANALYSIS')
        lines.append('=' * 55)
        lines.append(f'\n  Input: "{data[:50]}..." ({len(data)} chars, {len(data)*8} bits)')

        rle = RunLengthEncoding.encode(data)
        rle_ratio = (1 - len(rle) / max(len(data), 1)) * 100
        lines.append(f'\n  Run-Length Encoding:')
        lines.append(f'    Encoded: {len(rle)} chars')
        lines.append(f'    Ratio: {rle_ratio:.1f}%')

        huff = HuffmanCoding()
        huff.build(data)
        lines.append(f'\n  Huffman Coding:')
        lines.append(f'    Original: {huff.original_size} bits')
        lines.append(f'    Compressed: {huff.compressed_size} bits')
        lines.append(f'    Ratio: {huff.compression_ratio:.1f}%')
        lines.append(f'    Avg code length: {huff.avg_code_length:.2f} bits')
        lines.append(f'    Unique symbols: {len(huff.codes)}')

        lz77 = LZ77Simulator.compress(data)
        lz77_size = sum(1 for o, l, c in lz77) * (8 + 8 + 8)
        lz77_ratio = (1 - lz77_size / max(len(data) * 8, 1)) * 100
        lines.append(f'\n  LZ77 (simulated):')
        lines.append(f'    Tokens: {len(lz77)}')
        lines.append(f'    Estimated size: {lz77_size} bits')
        lines.append(f'    Ratio: {lz77_ratio:.1f}%')

        return '\n'.join(lines)


def demo():
    print('=' * 60)
    print('  COMPRESSION TOOLKIT DEMO')
    print('=' * 60)

    text1 = 'AAAAABBBCCDAA'
    print(f'\n--- RLE ---')
    print(RunLengthEncoding.visualize(text1))
    decoded = RunLengthEncoding.decode(RunLengthEncoding.encode(text1))
    print(f'  Decoded: "{decoded}" ("Match: {decoded == text1}")')

    text2 = 'abracadabra'
    print(f'\n--- Huffman Coding ---')
    huff = HuffmanCoding()
    huff.build(text2)
    print(f'  Input: "{text2}"')
    print(huff.code_table())
    encoded = huff.encode(text2)
    decoded = huff.decode(encoded)
    print(f'\n  Encoded: {encoded}')
    print(f'  Decoded: "{decoded}" (Match: {decoded == text2})')
    print(f'  Compression: {huff.compression_ratio:.1f}%')

    text3 = 'abcabcabcabcabc'
    print(f'\n--- LZ77 ---')
    tokens = LZ77Simulator.compress(text3)
    print(LZ77Simulator.visualize(tokens))

    print(f'\n--- Full Analysis: "she sells sea shells by the sea shore" ---')
    analysis = CompressionAnalyzer.analyze('she sells sea shells by the sea shore')
    print(analysis)


if __name__ == '__main__':
    demo()
