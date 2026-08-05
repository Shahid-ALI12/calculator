#!/usr/bin/env python3
"""
Markov Chain Text Generator
Generate text using Markov chains trained on input text.
Supports configurable order, multiple training texts, and ASCII word cloud.
"""

import random
import re
import math
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Optional


class MarkovChain:
    """Text generation using Markov chains."""

    def __init__(self, order: int = 2):
        self.order = order
        self.transitions: Dict[Tuple[str, ...], Counter] = defaultdict(Counter)
        self.starts: List[Tuple[str, ...]] = []
        self.vocab: Counter = Counter()
        self._trained = False

    def train(self, text: str):
        """Train the Markov chain on input text."""
        words = re.findall(r"[a-zA-Z']+(?:'[a-zA-Z]+)?|[.!?,;:]", text)
        if len(words) <= self.order:
            return

        for i in range(len(words) - self.order):
            state = tuple(words[i:i + self.order])
            next_word = words[i + self.order]
            self.transitions[state][next_word] += 1
            if i == 0:
                self.starts.append(state)

        for w in words:
 if w.isalpha():
                self.vocab[w.lower()] += 1

        self._trained = True

    def generate(self, max_words: int = 50, temperature: float = 1.0) -> str:
        """Generate text from the trained model."""
        if not self._trained or not self.starts:
            return "(Model not trained yet)"

        state = random.choice(self.starts)
        result = list(state)

        for _ in range(max_words - self.order):
            if state not in self.transitions:
                break

            next_words = self.transitions[state]
            if temperature == 0:
                word = next_words.most_common(1)[0][0]
            else:
                weights = [count ** (1.0 / temperature) for count in next_words.values()]
                word = random.choices(list(next_words.keys()), weights=weights, k=1)[0]

            result.append(word)
            if word in ('.', '!', '?'):
                break
            state = tuple(result[-self.order:])

        # Format punctuation
        text = " ".join(result)
        text = re.sub(r"\s+([.!?,;:])", r"\1", text)
        text = re.sub(r"([.!?,;:])([A-Z])", r"\1 \2", text)
        return text

    def generate_sentences(self, count: int = 3, max_words: int = 50) -> str:
        """Generate multiple sentences."""
        sentences = []
        for _ in range(count):
            sent = self.generate(max_words)
            if sent and sent != "(Model not trained yet)":
                sentences.append(sent)
        return " ".join(sentences)

    def top_words(self, n: int = 20) -> List[Tuple[str, int]]:
        return self.vocab.most_common(n)

    def word_cloud_ascii(self, width: int = 50, height: int = 12) -> str:
        """Generate a simple ASCII word cloud."""
        top = self.top_words(30)
        if not top:
            return "  (no words)"
        max_freq = top[0][1]
        grid = [[' '] * width for _ in range(height)]
        placed = []
        for word, freq in top:
            wlen = len(word)
            bar_len = max(1, int((freq / max_freq) * (width // 3)))
            block = word + ' ' * max(1, bar_len - wlen)
            blen = len(block)
            if blen > width:
                continue

            for attempt in range(100):
                r = random.randint(0, height - 1)
                c = random.randint(0, width - blen)
                fits = all(
                    grid[r][c+i] == ' ' or grid[r][c+i] == block[i]
                    for i in range(blen) if c + i < width
                )
                if fits and c + blen <= width:
                    for i, ch in enumerate(block):
                        if grid[r][c + i] == ' ':
                            grid[r][c + i] = ch
                    placed.append((word, freq))
                    break

        lines = [''.join(row) for row in grid]
        return '\n'.join('  ' + line for line in lines)

    @property
    def vocabulary_size(self) -> int:
        return len(self.vocab)

    @property
    def state_count(self) -> int:
        return len(self.transitions)

    def transition_matrix_sample(self, state: Tuple[str, ...], top_n: int = 5) -> List[Tuple[str, float]]:
        """Get top transitions from a state with probabilities."""
        if state not in self.transitions:
            return []
        total = sum(self.transitions[state].values())
        return [
            (word, count / total)
            for word, count in self.transitions[state].most_common(top_n)
        ]


def demo():
    print("=" * 60)
    print("  MARKOV CHAIN TEXT GENERATOR")
    print("=" * 60)

    training_text = """
    The quick brown fox jumps over the lazy dog. The fox was very
    quick and the dog was very lazy. A quick brown fox can jump
    over many obstacles. The lazy dog slept all day while the fox
    played in the field. Brown foxes are known for their speed and
    agility. The dog woke up and chased the fox but the fox was
    too quick. Every morning the fox would run through the field
    and every evening the dog would watch from the porch. The brown
    fox loved to jump and the lazy dog loved to sleep. Nature is
    beautiful and the field was full of flowers. The quick fox
    enjoyed the sunshine and the lazy dog enjoyed the shade.
    """

    mc = MarkovChain(order=2)
    mc.train(training_text)

    print(f"\n  Vocabulary size: {mc.vocabulary_size}")
    print(f"  Unique states: {mc.state_count}")

    print(f"\n  Top 10 words:")
    for word, freq in mc.top_words(10):
        bar = '#' * freq
        print(f"    {word:<12} {bar} ({freq})")

    print(f"\n  Sample transitions from ('the', 'quick'):")
    for word, prob in mc.transition_matrix_sample(('the', 'quick')):
        print(f"    -> {word:<15} {prob:.1%}")

    print(f"\n--- Generated Text (temperature=0.5) ---")
    for _ in range(5):
        print(f"  {mc.generate(max_words=30, temperature=0.5)}")

    print(f"\n--- Generated Text (temperature=1.5) ---")
    for _ in range(3):
        print(f"  {mc.generate(max_words=30, temperature=1.5)}")

    print(f"\n--- Multi-sentence ---")
    print(f"  {mc.generate_sentences(count=5, max_words=100)}")


if __name__ == "__main__":
    random.seed(42)
    demo()
