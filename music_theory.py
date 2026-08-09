#!/usr/bin/env python3
"""
Music Theory Toolkit
Scales, chords, intervals, circle of fifths, chord progressions,
and ASCII piano keyboard visualization.
"""

import math
from typing import List, Tuple, Dict, Optional

NOTES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
NOTE_ALIASES = {'Db': 'C#', 'Eb': 'D#', 'Fb': 'E', 'Gb': 'F#', 'Ab': 'G#', 'Bb': 'A#', 'Cb': 'B'}
ENHARMONIC = {'C#': 'Db', 'D#': 'Eb', 'F#': 'Gb', 'G#': 'Ab', 'A#': 'Bb', 'B': 'Cb', 'E': 'Fb'}

SCALE_INTERVALS = {
    'major':         [0, 2, 4, 5, 7, 9, 11],
    'natural_minor': [0, 2, 3, 5, 7, 8, 10],
    'harmonic_minor': [0, 2, 3, 5, 7, 8, 11],
    'melodic_minor': [0, 2, 3, 5, 7, 9, 11],
    'dorian':       [0, 2, 3, 5, 7, 9, 10],
    'phrygian':     [0, 1, 3, 5, 7, 8, 10],
    'lydian':       [0, 2, 4, 6, 7, 9, 11],
    'mixolydian':   [0, 2, 4, 5, 7, 9, 10],
    'locrian':      [0, 1, 3, 5, 6, 8, 10],
    'pentatonic':   [0, 2, 4, 7, 9],
    'blues':        [0, 3, 5, 6, 7, 10],
    'whole_tone':   [0, 2, 4, 6, 8, 10],
    'chromatic':    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
}

CHORD_TYPES = {
    'major':   [0, 4, 7],
    'minor':   [0, 3, 7],
    'dim':     [0, 3, 6],
    'aug':     [0, 4, 8],
    'sus2':    [0, 2, 7],
    'sus4':    [0, 5, 7],
    'maj7':    [0, 4, 7, 11],
    'min7':    [0, 3, 7, 10],
    'dom7':    [0, 4, 7, 10],
    'dim7':    [0, 3, 6, 9],
    'm7b5':    [0, 3, 6, 10],
    'add9':    [0, 4, 7, 14],
    'power':   [0, 7],
}

INTERVAL_NAMES = {
    0: 'Unison', 1: 'Minor 2nd', 2: 'Major 2nd', 3: 'Minor 3rd',
    4: 'Major 3rd', 5: 'Perfect 4th', 6: 'Tritone', 7: 'Perfect 5th',
    8: 'Minor 6th', 9: 'Major 6th', 10: 'Minor 7th', 11: 'Major 7th',
    12: 'Octave',
}


class MusicTheory:
    @staticmethod
    def resolve_note(name: str) -> str:
        name = name.strip().capitalize()
        return NOTE_ALIASES.get(name, name)

    @staticmethod
    def note_to_midi(name: str, octave: int = 4) -> int:
        name = MusicTheory.resolve_note(name)
        return (octave + 1) * 12 + NOTES.index(name)

    @staticmethod
    def midi_to_freq(midi: int) -> float:
        return 440.0 * (2.0 ** ((midi - 69) / 12.0))

    @staticmethod
    def note_freq(name: str, octave: int = 4) -> float:
        return MusicTheory.midi_to_freq(MusicTheory.note_to_midi(name, octave))

    @staticmethod
    def scale(root: str, scale_type: str) -> List[str]:
        root = MusicTheory.resolve_note(root)
        idx = NOTES.index(root)
        intervals = SCALE_INTERVALS.get(scale_type)
        if not intervals:
            raise ValueError(f"Unknown scale: {scale_type}. Available: {list(SCALE_INTERVALS.keys())}")
        return [NOTES[(idx + i) % 12] for i in intervals]

    @staticmethod
    def chord(root: str, chord_type: str) -> List[str]:
        root = MusicTheory.resolve_note(root)
        idx = NOTES.index(root)
        intervals = CHORD_TYPES.get(chord_type)
        if not intervals:
            raise ValueError(f"Unknown chord: {chord_type}. Available: {list(CHORD_TYPES.keys())}")
        return [NOTES[(idx + i) % 12] for i in intervals]

    @staticmethod
    def interval(n1: str, n2: str) -> dict:
        n1, n2 = MusicTheory.resolve_note(n1), MusicTheory.resolve_note(n2)
        semi = (NOTES.index(n2) - NOTES.index(n1)) % 12
        return {'semitones': semi, 'name': INTERVAL_NAMES.get(semi, f'{semi} semitones')}

    @staticmethod
    def circle_of_fifths() -> List[str]:
        result = ['C']
        for _ in range(11):
            idx = (NOTES.index(result[-1]) + 7) % 12
            result.append(NOTES[idx])
        return result

    @staticmethod
    def relative_minor(root: str) -> str:
        root = MusicTheory.resolve_note(root)
        idx = (NOTES.index(root) + 9) % 12
        return NOTES[idx]

    @staticmethod
    def relative_major(root: str) -> str:
        root = MusicTheory.resolve_note(root)
        idx = (NOTES.index(root) + 3) % 12
        return NOTES[idx]

    @staticmethod
    def render_piano(notes: List[str], start_octave: int = 4, octaves: int = 1) -> str:
        highlight = set(n.upper() for n in notes)
        lines = []
        for oct_num in range(start_octave, start_octave + octaves):
            top = '  '
            mid = '  '
            bot = '  '
            for i, note in enumerate(NOTES):
                is_black = '#' in note
                if is_black:
                    top += ' ## '
                    if note in highlight:
                        mid += ' ^ ' + note[-1] + '^'
                    else:
                        mid += '    '
                    bot += '    '
                else:
                    top += '    '
                    if note in highlight:
                        mid += ' [' + note + ']'
                    else:
                        mid += '  ' + note + ' '
                    bot += '####'
            lines.append(f'{top}  | Oct {oct_num}')
            lines.append(f'{mid}')
            lines.append(f'{bot}')
            lines.append('')
        return '\n'.join(lines)

    @staticmethod
    def chord_progression(root: str, progression: str) -> List[List[str]]:
        root = MusicTheory.resolve_note(root)
        major_scale = MusicTheory.scale(root, 'major')
        triads = {
            'I': (major_scale[0], 'major'),
            'ii': (major_scale[1], 'minor'),
            'iii': (major_scale[2], 'minor'),
            'IV': (major_scale[3], 'major'),
            'V': (major_scale[4], 'major'),
            'vi': (major_scale[5], 'minor'),
            'vii': (major_scale[6], 'dim'),
        }
        roman_numerals = [x.strip() for x in progression.split('-')]
        result = []
        for rn in roman_numerals:
            if rn in triads:
                r, t = triads[rn]
                result.append(MusicTheory.chord(r, t))
        return result

    @staticmethod
    def freq_to_note(freq: float) -> str:
        midi = int(round(12 * math.log2(freq / 440.0) + 69))
        midi = max(0, min(127, midi))
        note = NOTES[midi % 12]
        octave = (midi // 12) - 1
        cents = int(round(1200 * math.log2(freq / MusicTheory.midi_to_freq(midi))))
        flat = ENHARMONIC.get(note, '')
        if flat:
            return f'{note}/{flat}{octave} ({cents:+d} cents)'
        return f'{note}{octave} ({cents:+d} cents)'


def demo():
    print('=' * 55)
    print('  MUSIC THEORY TOOLKIT DEMO')
    print('=' * 55)

    print('\n--- C Major Scale ---')
    scale = MusicTheory.scale('C', 'major')
    print(f'  Notes: {" ".join(scale)}')
    print(MusicTheory.render_piano(scale))

    print('\n--- Chords in C Major ---')
    for name in ['C major', 'D minor', 'E minor', 'F major', 'G major', 'A minor', 'B dim']:
        root, ctype = name.split()
        chord = MusicTheory.chord(root, ctype)
        print(f'  {name}: {" ".join(chord)}')

    print('\n--- Circle of Fifths ---')
    cof = MusicTheory.circle_of_fifths()
    print(f'  {" -> ".join(cof)}')

    print('\n--- Intervals from C ---')
    for n in ['C', 'D', 'E', 'F', 'G', 'A', 'B']:
        iv = MusicTheory.interval('C', n)
        print(f'  C -> {n}: {iv["name"]} ({iv["semitones"]} semitones)')

    print('\n--- Chord Progression: I-V-vi-IV in G ---')
    prog = MusicTheory.chord_progression('G', 'I-V-vi-IV')
    for i, ch in enumerate(prog, 1):
        print(f'  {i}. {" ".join(ch)}')

    print('\n--- Note Frequencies ---')
    for note in ['C', 'E', 'G', 'A']:
        for oct in [3, 4, 5]:
            print(f'  {note}{oct}: {MusicTheory.note_freq(note, oct):.2f} Hz')

    print('\n--- Available Scales ---')
    for name in SCALE_INTERVALS:
        notes = MusicTheory.scale('C', name)
        print(f'  {name:<18} {" ".join(notes)}')

    print(f'\n--- Frequency 440 Hz = ---')
    print(f'  {MusicTheory.freq_to_note(440)}')


if __name__ == '__main__':
    demo()
