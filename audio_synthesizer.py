"""
Audio Synthesizer - Mathematical Sound Wave Generator

Generates, visualizes, and manipulates sound waves using pure math.
Renders waveforms, harmonics, and beats as ASCII art.
No external dependencies!

Note: This creates mathematical representations of sound waves.
To hear actual audio, pipe the generated samples to a WAV file.
"""

import math
import random


# ─── WAVE GENERATORS ─────────────────────────────────────────────────────────

def sine_wave(t, freq=1.0, amp=1.0, phase=0.0):
    """Generate a sine wave value at time t.
    
    Args:
        t: Time value (seconds)
        freq: Frequency in Hz (default 1.0)
        amp: Amplitude 0.0-1.0 (default 1.0)
        phase: Phase offset in radians (default 0.0)
    
    Returns:
        Float value between -amp and +amp
    """
    return amp * math.sin(2 * math.pi * freq * t + phase)


def square_wave(t, freq=1.0, amp=1.0, phase=0.0):
    """Generate a square wave value at time t."""
    val = math.sin(2 * math.pi * freq * t + phase)
    return amp if val >= 0 else -amp


def sawtooth_wave(t, freq=1.0, amp=1.0, phase=0.0):
    """Generate a sawtooth wave value at time t."""
    period = 1.0 / freq if freq > 0 else 1.0
    t_shifted = (t + phase / (2 * math.pi * freq)) if freq > 0 else t
    return amp * (2 * ((t_shifted / period) - math.floor(t_shifted / period + 0.5)))


def triangle_wave(t, freq=1.0, amp=1.0, phase=0.0):
    """Generate a triangle wave value at time t."""
    period = 1.0 / freq if freq > 0 else 1.0
    t_shifted = (t + phase / (2 * math.pi * freq)) if freq > 0 else t
    x = (t_shifted / period) - math.floor(t_shifted / period + 0.5)
    return amp * (2 * abs(2 * x - 1) - 1)


def noise_wave(t, amp=1.0, seed=None):
    """Generate white noise at time t."""
    if seed is not None:
        state = random.getstate()
        random.seed(int(t * 10000) + seed)
    val = random.uniform(-amp, amp)
    if seed is not None:
        random.setstate(state)
    return val


def pulse_wave(t, freq=1.0, amp=1.0, duty_cycle=0.5):
    """Generate a pulse wave (variable duty cycle) at time t."""
    period = 1.0 / freq if freq > 0 else 1.0
    pos = (t % period) / period
    return amp if pos < duty_cycle else -amp * (1 - duty_cycle) / duty_cycle if duty_cycle > 0 else 0


# ─── WAVE OPERATIONS ─────────────────────────────────────────────────────────

def superpose(*waves):
    """Superpose (add) multiple wave functions.
    
    Args:
        *waves: Callable wave functions
    
    Returns:
        A new function that returns the sum of all waves
    """
    def combined(t):
        return sum(w(t) for w in waves)
    return combined


def amplitude_modulate(carrier, modulator, mod_depth=1.0):
    """Amplitude modulate a carrier wave with a modulator.
    
    AM formula: output = carrier(t) * (1 + mod_depth * modulator(t))
    """
    def am_wave(t):
        return carrier(t) * (1 + mod_depth * modulator(t))
    return am_wave


def frequency_modulate(carrier_freq, modulator, modulation_index=1.0):
    """Frequency modulate a sine wave.
    
    FM formula: output = sin(2*pi*fc*t + modulation_index * modulator(t))
    """
    def fm_wave(t):
        return math.sin(2 * math.pi * carrier_freq * t + modulation_index * modulator(t))
    return fm_wave


def apply_envelope(wave_func, attack=0.05, decay=0.1, sustain=0.7, release=0.2, duration=1.0):
    """Apply ADSR envelope to a wave function.
    
    Args:
        wave_func: Wave function to shape
        attack: Attack time (0 to 1)
        decay: Decay time (0 to 1)
        sustain: Sustain level (0 to 1)
        release: Release time (0 to 1)
        duration: Total note duration
    """
    def shaped(t):
        if t < 0 or t > duration:
            return 0.0
        if t < attack:
            return wave_func(t) * (t / attack)
        elif t < attack + decay:
            decay_progress = (t - attack) / decay
            level = 1.0 - (1.0 - sustain) * decay_progress
            return wave_func(t) * level
        elif t < duration - release:
            return wave_func(t) * sustain
        else:
            release_progress = (t - (duration - release)) / release
            return wave_func(t) * sustain * (1 - release_progress)
    return shaped


def generate_samples(wave_func, duration, sample_rate=44100):
    """Generate discrete samples from a wave function.
    
    Args:
        wave_func: Wave function
        duration: Duration in seconds
        sample_rate: Samples per second (default CD quality: 44100)
    
    Returns:
        List of float sample values
    """
    n_samples = int(duration * sample_rate)
    dt = 1.0 / sample_rate
    return [wave_func(i * dt) for i in range(n_samples)]


# ─── MUSICAL NOTES & SCALES ──────────────────────────────────────────────────

NOTE_FREQUENCIES = {
    'C0': 16.35, 'C#0': 17.32, 'D0': 18.35, 'D#0': 19.45, 'E0': 20.60,
    'F0': 21.83, 'F#0': 23.12, 'G0': 24.50, 'G#0': 25.96, 'A0': 27.50,
    'A#0': 29.14, 'B0': 30.87,
}

# Generate all notes C0 to B8
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
for octave in range(9):
    for i, name in enumerate(NOTE_NAMES):
        note_name = f"{name}{octave}"
        if note_name not in NOTE_FREQUENCIES:
            NOTE_FREQUENCIES[note_name] = 16.35 * (2 ** (octave * 12 + i) / 12)

SCALES = {
    'Major':         [0, 2, 4, 5, 7, 9, 11],
    'Minor':         [0, 2, 3, 5, 7, 8, 10],
    'Harmonic Minor':[0, 2, 3, 5, 7, 8, 11],
    'Melodic Minor': [0, 2, 3, 5, 7, 9, 11],
    'Pentatonic':    [0, 2, 4, 7, 9],
    'Blues':         [0, 3, 5, 6, 7, 10],
    'Chromatic':     [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
    'Dorian':        [0, 2, 3, 5, 7, 9, 10],
    'Phrygian':      [0, 1, 3, 5, 7, 8, 10],
    'Lydian':        [0, 2, 4, 6, 7, 9, 11],
    'Mixolydian':    [0, 2, 4, 5, 7, 9, 10],
    'Locrian':       [0, 1, 3, 5, 6, 8, 10],
}


def get_scale_notes(root='C', scale_name='Major', octave=4):
    """Get list of note frequencies for a musical scale.
    
    Args:
        root: Root note name (e.g., 'C', 'D#')
        scale_name: Scale name from SCALES dict
        octave: Starting octave
    
    Returns:
        List of (note_name, frequency) tuples
    """
    root_idx = NOTE_NAMES.index(root)
    intervals = SCALES.get(scale_name, SCALES['Major'])
    notes = []
    for interval in intervals:
        note_idx = (root_idx + interval) % 12
        note_octave = octave + (root_idx + interval) // 12
        note_name = f"{NOTE_NAMES[note_idx]}{note_octave}"
        freq = NOTE_FREQUENCIES.get(note_name, 440.0)
        notes.append((note_name, freq))
    return notes


def note_to_wave(note_name, wave_type='sine', amp=0.8):
    """Create a wave function for a musical note.
    
    Args:
        note_name: Note name like 'A4', 'C#5'
        wave_type: 'sine', 'square', 'sawtooth', 'triangle'
        amp: Amplitude
    
    Returns:
        Wave function
    """
    freq = NOTE_FREQUENCIES.get(note_name, 440.0)
    wave_map = {
        'sine': sine_wave, 'square': square_wave,
        'sawtooth': sawtooth_wave, 'triangle': triangle_wave,
    }
    generator = wave_map.get(wave_type, sine_wave)
    return lambda t: generator(t, freq=freq, amp=amp)


# ─── WAVEFORM VISUALIZATION ──────────────────────────────────────────────────

def render_waveform(wave_func, width=70, height=15, duration=2.0):
    """Render a waveform as ASCII art.
    
    Args:
        wave_func: Wave function
        width: Character width of display
        height: Character height of display
        duration: Duration of wave to show
    
    Returns:
        List of strings forming the ASCII waveform
    """
    canvas = [[' ' for _ in range(width)] for _ in range(height)]
    mid = height // 2

    # Sample the wave
    samples = []
    for col in range(width):
        t = (col / width) * duration
        val = wave_func(t)
        samples.append(val)

    # Find max amplitude for scaling
    max_amp = max(abs(s) for s in samples) if samples else 1.0
    if max_amp == 0:
        max_amp = 1.0

    # Draw center line
    for col in range(width):
        canvas[mid][col] = '-'

    # Draw waveform
    for col, val in enumerate(samples):
        normalized = val / max_amp  # -1 to 1
        row = int(mid - normalized * (mid - 1))
        row = max(0, min(height - 1, row))

        if canvas[row][col] == '-' or canvas[row][col] == ' ':
            canvas[row][col] = '#' if abs(normalized) > 0.7 else '*' if abs(normalized) > 0.4 else '+'

    return ["".join(row) for row in canvas]


def render_spectrum(harmonics, width=50, height=12):
    """Render a frequency spectrum / harmonic series as ASCII bar chart.
    
    Args:
        harmonics: List of (frequency, amplitude) tuples
        width, height: Display dimensions
    
    Returns:
        List of strings
    """
    if not harmonics:
        return ["  No harmonics to display."]

    canvas = [[' ' for _ in range(width)] for _ in range(height)]
    max_amp = max(h[1] for h in harmonics)
    if max_amp == 0:
        max_amp = 1.0

    bar_width = max(1, (width - 10) // len(harmonics))
    spacing = max(1, (width - 10) // len(harmonics))

    for i, (freq, amp) in enumerate(harmonics):
        bar_height = int((amp / max_amp) * (height - 2))
        x_start = 8 + i * spacing
        x_start = min(x_start, width - bar_width)

        for h_idx in range(bar_height):
            y = height - 2 - h_idx
            if 0 <= y < height:
                for dx in range(min(bar_width, width - x_start)):
                    if 0 <= x_start + dx < width:
                        canvas[y][x_start + dx] = '#'

    # Add frequency labels at bottom
    for i, (freq, amp) in enumerate(harmonics):
        x_start = 8 + i * spacing
        label = f"{freq:.0f}"
        for ci, ch in enumerate(label):
            if 0 <= x_start + ci < width:
                canvas[height - 1][x_start + ci] = ch

    # Y-axis labels
    for row in range(height - 1):
        val = max_amp * (height - 2 - row) / (height - 2) if height > 2 else max_amp
        label = f"{val:.1f}"
        for ci, ch in enumerate(label):
            if ci < 5:
                canvas[row][ci] = ch

    return ["".join(row) for row in canvas]


def render_piano_keys(n_notes=14, start_note='C4'):
    """Render piano keys as ASCII art.
    
    Args:
        n_notes: Number of white keys to show
        start_note: Starting note
    
    Returns:
        List of strings
    """
    lines = []
    white_notes = []
    idx = NOTE_NAMES.index(start_note[0] + ('#' if '#' in start_note else ''))
    octave = int(start_note[-1]) if start_note[-1].isdigit() else 4

    # Generate white keys
    count = 0
    pos = idx
    oct_count = octave
    while count < n_notes:
        name = NOTE_NAMES[pos % 12]
        if '#' not in name:
            white_notes.append(f"{name}{oct_count}")
            count += 1
        pos += 1
        if pos % 12 == 0 and pos > idx:
            oct_count += 1

    # Draw white keys (top row)
    top = "  +" + "+".join("---" for _ in white_notes) + "+"
    lines.append(top)
    for _ in range(3):
        row = "  |" + "|".join("   " for _ in white_notes) + "|"
        lines.append(row)
    # Bottom row with note labels
    bot = "  |" + "|".join(f"{n:^3}" for n in white_notes) + "|"
    lines.append(bot)
    lines.append("  +" + "+".join("---" for _ in white_notes) + "+")

    return lines


def analyze_harmonics(wave_func, base_freq, n_harmonics=8, duration=1.0, sample_rate=1000):
    """Approximate harmonic analysis using DFT-like sampling.
    
    Computes the amplitude of each harmonic of the base frequency.
    
    Returns:
        List of (harmonic_freq, amplitude) tuples
    """
    n_samples = int(duration * sample_rate)
    dt = 1.0 / sample_rate
    samples = [wave_func(i * dt) for i in range(n_samples)]

    harmonics = []
    for h in range(1, n_harmonics + 1):
        freq = base_freq * h
        cos_sum = 0.0
        sin_sum = 0.0
        for i, s in enumerate(samples):
            t = i * dt
            cos_sum += s * math.cos(2 * math.pi * freq * t)
            sin_sum += s * math.sin(2 * math.pi * freq * t)
        cos_sum /= n_samples
        sin_sum /= n_samples
        amplitude = 2 * math.sqrt(cos_sum ** 2 + sin_sum ** 2)
        harmonics.append((freq, amplitude))

    return harmonics


def beats_demo(freq1, freq2, duration=3.0, sample_rate=1000):
    """Demonstrate acoustic beat phenomenon.
    
    When two frequencies are close, you hear 'beats' at the difference frequency.
    beat_freq = |freq1 - freq2|
    
    Returns:
        (wave_function, beat_frequency)
    """
    beat_freq = abs(freq1 - freq2)

    def beat_wave(t):
        return 0.5 * (math.sin(2 * math.pi * freq1 * t) + math.sin(2 * math.pi * freq2 * t))

    return beat_wave, beat_freq


def demo():
    """Run all audio synthesizer demonstrations."""
    print("=" * 60)
    print("  AUDIO SYNTHESIZER - Mathematical Sound Wave Generator")
    print("  Pure Python - No audio libraries needed!")
    print("=" * 60)
    print()
    print("  Features:")
    print("    - 6 wave types: sine, square, sawtooth, triangle, pulse, noise")
    print("    - Wave superposition, AM/FM modulation, ADSR envelopes")
    print("    - Musical scales & note frequencies (C0-B8)")
    print("    - ASCII waveform & spectrum visualization")
    print("    - Harmonic analysis & beat phenomenon")
    print()

    # 1. Basic waveforms
    print("[1] BASIC WAVEFORMS")
    for name, func, args in [
        ("Sine Wave (440 Hz)", sine_wave, {"freq": 440}),
        ("Square Wave (440 Hz)", square_wave, {"freq": 440}),
        ("Sawtooth Wave (440 Hz)", sawtooth_wave, {"freq": 440}),
        ("Triangle Wave (440 Hz)", triangle_wave, {"freq": 440}),
    ]:
        wave = lambda t, f=func, a=args: f(t, **a)
        print(f"\n  {name}:")
        for line in render_waveform(wave, width=60, height=10, duration=0.01):
            print(f"    {line}")

    # 2. Wave superposition
    print("\n\n[2] WAVE SUPERPOSITION")
    w1 = lambda t: sine_wave(t, freq=3, amp=1.0)
    w2 = lambda t: sine_wave(t, freq=7, amp=0.5)
    w3 = lambda t: sine_wave(t, freq=13, amp=0.25)
    combined = superpose(w1, w2, w3)
    print("  Sine(3Hz) + 0.5*Sine(7Hz) + 0.25*Sine(13Hz):")
    for line in render_waveform(combined, width=60, height=10, duration=1.0):
        print(f"    {line}")

    # 3. AM and FM
    print("\n\n[3] MODULATION")
    carrier = lambda t: sine_wave(t, freq=8, amp=1.0)
    modulator = lambda t: sine_wave(t, freq=1.5, amp=0.7)
    am = amplitude_modulate(carrier, modulator, mod_depth=0.8)
    print("  Amplitude Modulation (carrier=8Hz, mod=1.5Hz):")
    for line in render_waveform(am, width=60, height=10, duration=2.0):
        print(f"    {line}")

    fm = frequency_modulate(8, modulator, modulation_index=3.0)
    print("\n  Frequency Modulation (carrier=8Hz, mod=1.5Hz, idx=3):")
    for line in render_waveform(fm, width=60, height=10, duration=2.0):
        print(f"    {line}")

    # 4. ADSR Envelope
    print("\n\n[4] ADSR ENVELOPE")
    raw = lambda t: sine_wave(t, freq=15, amp=1.0)
    enveloped = apply_envelope(raw, attack=0.2, decay=0.3, sustain=0.5, release=0.5, duration=3.0)
    print("  Sine wave with ADSR envelope (A=0.2, D=0.3, S=0.5, R=0.5):")
    for line in render_waveform(enveloped, width=60, height=10, duration=3.0):
        print(f"    {line}")

    # 5. Musical scales
    print("\n\n[5] MUSICAL SCALES")
    for scale_name in ['Major', 'Minor', 'Pentatonic', 'Blues']:
        notes = get_scale_notes(root='C', scale_name=scale_name, octave=4)
        freqs = [f"{n}:{f:.1f}" for n, f in notes]
        print(f"  C {scale_name} (octave 4): {', '.join(freqs)}")

    # 6. Harmonics
    print("\n\n[6] HARMONIC ANALYSIS")
    square_w = lambda t: square_wave(t, freq=3, amp=1.0)
    harmonics = analyze_harmonics(square_w, base_freq=3, n_harmonics=8, duration=2.0)
    print(f"  Square Wave (3 Hz) - Harmonic breakdown:")
    for line in render_spectrum(harmonics, width=55, height=10):
        print(f"    {line}")

    saw_w = lambda t: sawtooth_wave(t, freq=3, amp=1.0)
    harmonics2 = analyze_harmonics(saw_w, base_freq=3, n_harmonics=8, duration=2.0)
    print(f"\n  Sawtooth Wave (3 Hz) - Harmonic breakdown:")
    for line in render_spectrum(harmonics2, width=55, height=10):
        print(f"    {line}")

    # 7. Beats
    print("\n\n[7] ACOUSTIC BEATS")
    beat_wave, beat_freq = beats_demo(10, 11, duration=3.0)
    print(f"  Two frequencies: 10 Hz and 11 Hz")
    print(f"  Beat frequency: {beat_freq} Hz (you'd hear 1 beat per second)")
    for line in render_waveform(beat_wave, width=60, height=10, duration=3.0):
        print(f"    {line}")

    # 8. Piano keys
    print("\n\n[8] PIANO KEYBOARD")
    for line in render_piano_keys(14, 'C4'):
        print(line)

    print("\n" + "=" * 60)
    print("  All audio demos completed!")
    print("=" * 60)


if __name__ == "__main__":
    demo()
