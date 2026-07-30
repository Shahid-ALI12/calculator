#!/usr/bin/env python3
"""
Text Analyzer Module
Comprehensive text analysis: word/char/sentence count, readability scores,
frequency analysis, longest word, unique words, and more.
No external dependencies.
"""

import re
import math
import string
from collections import Counter
from typing import Dict, List, Tuple, Optional


class TextAnalyzer:
    """Analyze text and extract comprehensive statistics."""

    def __init__(self, text: str):
        self.text = text
        self.words = re.findall(r"[a-zA-Z'-]+", text.lower())
        self.sentences = re.split(r'[.!?]+', text)
        self.sentences = [s.strip() for s in self.sentences if s.strip()]
        self.paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        self.char_no_space = len(text.replace(' ', '').replace('\n', ''))
        self.char_with_space = len(text)
        self.word_freq = Counter(self.words)

    @property
    def word_count(self) -> int:
        return len(self.words)

    @property
    def sentence_count(self) -> int:
        return len(self.sentences)

    @property
    def paragraph_count(self) -> int:
        return len(self.paragraphs)

    @property
    def unique_words(self) -> int:
        return len(self.word_freq)

    @property
    def avg_word_length(self) -> float:
        if not self.words:
            return 0
        return sum(len(w.strip("'-")) for w in self.words) / len(self.words)

    @property
    def avg_sentence_length(self) -> float:
        if not self.sentences:
            return 0
        return len(self.words) / len(self.sentences)

    @property
    def longest_word(self) -> str:
        clean = [w.strip("'-") for w in self.words if w.strip("'-")]
        return max(clean, key=len) if clean else ""

    @property
    def shortest_word(self) -> str:
        clean = [w.strip("'-") for w in self.words if w.strip("'-")]
        return min(clean, key=len) if clean else ""

    def top_words(self, n: int = 10) -> List[Tuple[str, int]]:
        return self.word_freq.most_common(n)

    def char_frequency(self, case_sensitive: bool = False) -> Dict[str, int]:
        text = self.text if case_sensitive else self.text.lower()
        freq = Counter(c for c in text if c.isalpha())
        return dict(freq.most_common())

    def word_frequency_chart(self, n: int = 10) -> str:
        top = self.top_words(n)
        if not top:
            return "  No words to analyze."
        max_len = max(len(w) for w, _ in top)
        max_count = top[0][1]
        lines = []
        for word, count in top:
 bar_len = int((count / max_count) * 30)
            bar = "█" * bar_len
            lines.append(f"  {word:>{max_len}}  {bar}  ({count})")
        return "\n".join(lines)

    @property
    def reading_time_minutes(self) -> float:
        return len(self.words) / 200

    @property
    def speaking_time_minutes(self) -> float:
        return len(self.words) / 130

    def readability(self) -> dict:
        words = len(self.words)
        sentences = len(self.sentences)
        syllables = sum(self._count_syllables(w) for w in self.words)
        polysyllables = sum(1 for w in self.words if self._count_syllables(w) >= 3)

        result = {}

        if words > 0 and sentences > 0:
            asl = words / sentences
            asw = syllables / words

            flesch = 206.835 - (1.015 * asl) - (84.6 * asw)
            result['flesch_reading_ease'] = round(max(0, min(100, flesch)), 1)
            if flesch >= 90:
                result['flesch_grade'] = "Very Easy (5th grade)"
            elif flesch >= 80:
                result['flesch_grade'] = "Easy (6th grade)"
            elif flesch >= 70:
                result['flesch_grade'] = "Fairly Easy (7th grade)"
            elif flesch >= 60:
                result['flesch_grade'] = "Standard (8th-9th)"
            elif flesch >= 50:
                result['flesch_grade'] = "Fairly Difficult (10th-12th)"
            elif flesch >= 30:
                result['flesch_grade'] = "Difficult (College)"
            else:
                result['flesch_grade'] = "Very Difficult (Graduate)"

            flesch_kincaid = 0.39 * asl + 11.8 * asw - 15.59
            result['flesch_kincaid_grade'] = round(flesch_kincaid, 1)

            coleman = 5.89 * (words / max(sentences, 1)) - 0.3 * (syllables / max(words, 1)) - 15.8
            result['coleman_liau_index'] = round(coleman, 1)

            ari = 4.71 * (self.char_no_space / max(words, 1)) + 0.5 * asl - 21.43
            result['ari'] = round(ari, 1)

            if polysyllables > 0:
                gf = 0.39 * asl + 11.8 * (syllables / max(words, 1)) - 15.59
                result['gunning_fog'] = round(gf, 1)

        return result

    def search(self, pattern: str) -> List[Tuple[int, str]]:
        results = []
        for i, sentence in enumerate(self.sentences, 1):
            if re.search(pattern, sentence, re.IGNORECASE):
                results.append((i, sentence))
        return results

    def vocabulary_richness(self) -> dict:
        total = len(self.words)
        unique = len(self.word_freq)
        hapax = sum(1 for c in self.word_freq.values() if c == 1)
        return {
            "total_words": total,
            "unique_words": unique,
            "hapax_legomena": hapax,
            "type_token_ratio": round(unique / total, 4) if total > 0 else 0,
            "richness": round(hapax / total, 4) if total > 0 else 0,
        }

    @staticmethod
    def _count_syllables(word: str) -> int:
        word = word.lower().strip("'-")
        if not word:
            return 0
        if word.endswith('e'):
            word = word[:-1]
        if not word:
            return 0
        count = len(re.findall(r'[aeiouy]+', word))
        return max(count, 1)

    def full_report(self) -> str:
        lines = []
        lines.append("\n" + "=" * 55)
        lines.append("  TEXT ANALYSIS REPORT")
        lines.append("=" * 55)

        lines.append("\n  Basic Statistics:")
        lines.append(f"    Characters (with spaces):    {self.char_with_space}")
        lines.append(f"    Characters (no spaces):      {self.char_no_space}")
        lines.append(f"    Words:                        {self.word_count}")
        lines.append(f"    Unique Words:                {self.unique_words}")
        lines.append(f"    Sentences:                    {self.sentence_count}")
        lines.append(f"    Paragraphs:                   {self.paragraph_count}")
        lines.append(f"    Avg Word Length:              {self.avg_word_length:.1f} chars")
        lines.append(f"    Avg Sentence Length:          {self.avg_sentence_length:.1f} words")
        lines.append(f"    Longest Word:                 '{self.longest_word}' ({len(self.longest_word)} chars)")
        lines.append(f"    Shortest Word:                '{self.shortest_word}' ({len(self.shortest_word)} chars)")

        rt = self.reading_time_minutes
        lines.append(f"    Reading Time:                  {int(rt)}m {int((rt%1)*60)}s (@ 200 wpm)")
        st = self.speaking_time_minutes
        lines.append(f"    Speaking Time:                 {int(st)}m {int((st%1)*60)}s (@ 130 wpm)")

        lines.append("\n  Vocabulary Richness:")
        vr = self.vocabulary_richness()
        lines.append(f"    Type-Token Ratio:             {vr['type_token_ratio']}")
        lines.append(f"    Hapax Legomena (used once):  {vr['hapax_legomena']}")

        lines.append("\n  Readability Scores:")
        readability = self.readability()
        for k, v in readability.items():
            lines.append(f"    {k.replace('_', ' ').title():<30} {v}")

        lines.append("\n  Top 10 Words:")
        lines.append(self.word_frequency_chart(10))

        return "\n".join(lines)


def demo():
    sample = """The quick brown fox jumps over the lazy dog. This pangram
contains every letter of the English alphabet at least once. Pangrams
are commonly used in font design and typography. They provide a quick
way to display the unique characteristics of a typeface. The most
famous pangram is probably the one you just read. Interestingly,
pangrams exist in many languages around the world. They serve as
useful tools for designers, programmers, and typographers alike.
A good pangram should be memorable and easy to type quickly."""

    analyzer = TextAnalyzer(sample)
    print(analyzer.full_report())

    print("\n  Sentences containing 'pangram':")
    for num, sentence in analyzer.search('pangram'):
        print(f"    [{num}] {sentence}")

    print("\n  Character Frequency (top 10):")
    cf = analyzer.char_frequency()
    for char, count in list(cf.items())[:10]:
        print(f"    '{char}': {count}")


if __name__ == "__main__":
    demo()
