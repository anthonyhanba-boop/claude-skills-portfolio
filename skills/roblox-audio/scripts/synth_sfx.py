"""Synthesise simple game sound effects to WAV using only the Python standard library.

    python synth_sfx.py --list
    python synth_sfx.py <preset> --out click.wav [--pitch 1.0] [--length 1.0] [--volume 0.8] [--seed 1]
    python synth_sfx.py all --out <dir>

No system Python? Blender ships one:
    blender --background --python synth_sfx.py -- <preset> --out click.wav

Output is 44.1 kHz 16-bit mono. These are placeholder-to-decent retro/arcade style sounds
(UI, pickups, jumps, hits, lasers, explosions); recorded or library audio is still the
right choice for realistic sounds, voices and music.
"""

import argparse
import math
import os
import random
import struct
import sys
import wave

RATE = 44100


def osc(shape, phase):
    """One sample of a waveform at `phase` measured in cycles."""
    p = phase % 1.0
    if shape == "sine":
        return math.sin(2 * math.pi * p)
    if shape == "square":
        return 1.0 if p < 0.5 else -1.0
    if shape == "saw":
        return 2.0 * p - 1.0
    if shape == "triangle":
        return 4.0 * abs(p - 0.5) - 1.0
    raise ValueError(shape)


def envelope(t, dur, attack, decay_power=2.0):
    """Fast linear attack then a curved fade to zero at `dur`."""
    if t < attack:
        return t / attack
    remaining = max(0.0, 1.0 - (t - attack) / max(dur - attack, 1e-6))
    return remaining ** decay_power


def tone(dur, f0, f1=None, shape="sine", attack=0.005, decay_power=2.0, vibrato=0.0, vib_rate=0.0, curve=1.0):
    """A pitched voice gliding from f0 to f1 (Hz). `curve` > 1 makes the glide start fast."""
    f1 = f0 if f1 is None else f1
    n = int(dur * RATE)
    out, phase = [], 0.0
    for i in range(n):
        t = i / RATE
        k = (t / dur) ** (1.0 / curve)
        freq = f0 + (f1 - f0) * k
        if vibrato:
            freq *= 1.0 + vibrato * math.sin(2 * math.pi * vib_rate * t)
        phase += freq / RATE
        out.append(osc(shape, phase) * envelope(t, dur, attack, decay_power))
    return out


def noise(dur, rng, attack=0.002, decay_power=2.0, lowpass0=1.0, lowpass1=1.0):
    """White noise through a one-pole low-pass whose openness slides lowpass0 -> lowpass1 (0..1)."""
    n = int(dur * RATE)
    out, y = [], 0.0
    for i in range(n):
        t = i / RATE
        a = lowpass0 + (lowpass1 - lowpass0) * (t / dur)
        y += a * (rng.uniform(-1, 1) - y)
        out.append(y * envelope(t, dur, attack, decay_power))
    return out


def mix(*layers):
    """Sum layers given as (samples, gain, start_seconds)."""
    length = max(len(s) + int(start * RATE) for s, _, start in layers)
    out = [0.0] * length
    for samples, gain, start in layers:
        offset = int(start * RATE)
        for i, v in enumerate(samples):
            out[offset + i] += v * gain
    return out


def build(preset, pitch, length, rng):
    p, L = pitch, length
    if preset == "ui_click":
        return mix((tone(0.035 * L, 1800 * p, 900 * p, "sine", 0.001, 3), 1.0, 0),
                   (noise(0.012 * L, rng, 0.0005, 3, 0.9, 0.5), 0.35, 0))
    if preset == "ui_hover":
        return tone(0.05 * L, 1100 * p, 1400 * p, "sine", 0.004, 2)
    if preset == "ui_open":
        return tone(0.14 * L, 420 * p, 880 * p, "triangle", 0.008, 1.6, curve=1.8)
    if preset == "ui_close":
        return tone(0.11 * L, 820 * p, 380 * p, "triangle", 0.006, 1.8, curve=1.8)
    if preset == "ui_error":
        return mix((tone(0.09 * L, 190 * p, 170 * p, "square", 0.004, 1.2), 0.6, 0),
                   (tone(0.14 * L, 150 * p, 130 * p, "square", 0.004, 1.4), 0.6, 0.11 * L))
    if preset == "coin":
        return mix((tone(0.07 * L, 988 * p, shape="square", attack=0.002, decay_power=1.0), 0.5, 0),
                   (tone(0.32 * L, 1319 * p, shape="square", attack=0.002, decay_power=2.2), 0.5, 0.07 * L))
    if preset == "pickup":
        return tone(0.16 * L, 520 * p, 1560 * p, "triangle", 0.004, 1.6, curve=0.7)
    if preset == "powerup":
        notes = [523, 659, 784, 1047, 1319]
        step = 0.075 * L
        return mix(*[(tone(step * (2.6 if i == len(notes) - 1 else 1.2), f * p, shape="square",
                           attack=0.003, decay_power=1.6), 0.45, i * step) for i, f in enumerate(notes)])
    if preset == "level_up":
        notes = [392, 523, 659, 784, 1047]
        step = 0.1 * L
        layers = [(tone(step * (4 if i == len(notes) - 1 else 1.3), f * p, shape="triangle", attack=0.004,
                        decay_power=1.5, vibrato=0.006, vib_rate=6), 0.6, i * step) for i, f in enumerate(notes)]
        layers += [(tone(step * 4, f * p * 2, shape="sine", attack=0.01, decay_power=2), 0.2, (len(notes) - 1) * step)
                   for f in (523, 659, 784)]
        return mix(*layers)
    if preset == "jump":
        return tone(0.2 * L, 260 * p, 720 * p, "square", 0.004, 1.5, curve=0.8)
    if preset == "land":
        return mix((tone(0.09 * L, 140 * p, 55 * p, "sine", 0.002, 2, curve=2), 1.0, 0),
                   (noise(0.06 * L, rng, 0.001, 2.5, 0.25, 0.05), 0.5, 0))
    if preset == "dash":
        return noise(0.24 * L, rng, 0.05 * L, 1.6, 0.05, 0.6)
    if preset == "swing":
        return noise(0.18 * L, rng, 0.07 * L, 2.2, 0.08, 0.45)
    if preset == "hit":
        return mix((tone(0.11 * L, 210 * p, 60 * p, "triangle", 0.001, 2, curve=2.5), 1.0, 0),
                   (noise(0.07 * L, rng, 0.0005, 2.5, 0.8, 0.1), 0.7, 0))
    if preset == "hit_heavy":
        return mix((tone(0.26 * L, 130 * p, 38 * p, "sine", 0.001, 1.8, curve=2.5), 1.0, 0),
                   (noise(0.16 * L, rng, 0.0005, 2.2, 0.6, 0.04), 0.8, 0),
                   (tone(0.05 * L, 900 * p, 300 * p, "square", 0.0005, 3), 0.25, 0))
    if preset == "hurt":
        return mix((tone(0.2 * L, 520 * p, 180 * p, "saw", 0.003, 1.5, curve=1.5), 0.6, 0),
                   (noise(0.08 * L, rng, 0.001, 2, 0.5, 0.1), 0.3, 0))
    if preset == "laser":
        return tone(0.22 * L, 1900 * p, 240 * p, "saw", 0.002, 1.6, curve=2.2)
    if preset == "shoot":
        return mix((noise(0.14 * L, rng, 0.0005, 2.6, 0.9, 0.08), 0.9, 0),
                   (tone(0.1 * L, 320 * p, 70 * p, "square", 0.0005, 2.2, curve=2.5), 0.6, 0))
    if preset == "explosion":
        return mix((noise(0.9 * L, rng, 0.003, 2.4, 0.5, 0.01), 1.0, 0),
                   (tone(0.6 * L, 95 * p, 28 * p, "sine", 0.002, 1.8, curve=2), 0.9, 0),
                   (noise(0.08 * L, rng, 0.0005, 3, 1.0, 0.6), 0.5, 0))
    if preset == "magic":
        layers = [(tone(0.5 * L, f * p, f * p * 1.5, "sine", 0.02, 1.8, vibrato=0.02, vib_rate=11), 0.35, i * 0.05 * L)
                  for i, f in enumerate((660, 990, 1320, 1760))]
        layers.append((noise(0.5 * L, rng, 0.15 * L, 2, 0.6, 0.9), 0.08, 0))
        return mix(*layers)
    if preset == "heal":
        return mix(*[(tone(0.45 * L, f * p, f * p * 1.02, "sine", 0.03, 1.6, vibrato=0.004, vib_rate=5), 0.4, i * 0.09 * L)
                     for i, f in enumerate((523, 659, 784, 1047))])
    if preset == "teleport":
        return mix((tone(0.4 * L, 200 * p, 2400 * p, "sine", 0.02, 1.2, vibrato=0.03, vib_rate=24, curve=0.5), 0.6, 0),
                   (noise(0.4 * L, rng, 0.2 * L, 2, 0.1, 0.9), 0.15, 0))
    if preset == "door":
        return mix((tone(0.3 * L, 90 * p, 70 * p, "saw", 0.03, 1.2, vibrato=0.05, vib_rate=17), 0.5, 0),
                   (noise(0.05 * L, rng, 0.001, 2.5, 0.3, 0.05), 0.8, 0.3 * L),
                   (tone(0.08 * L, 110 * p, 50 * p, "sine", 0.001, 2), 0.9, 0.3 * L))
    if preset == "footstep":
        return mix((noise(0.06 * L, rng, 0.002, 2.6, 0.22, 0.04), 1.0, 0),
                   (tone(0.05 * L, 110 * p, 60 * p, "sine", 0.002, 2), 0.5, 0))
    if preset == "splash":
        return mix((noise(0.5 * L, rng, 0.01, 2, 0.9, 0.15), 0.8, 0),
                   (tone(0.12 * L, 300 * p, 90 * p, "sine", 0.002, 2), 0.5, 0))
    if preset == "death":
        return mix(*[(tone(0.16 * L, f * p, f * p * 0.9, "square", 0.004, 1.3), 0.5, i * 0.14 * L)
                     for i, f in enumerate((440, 370, 311, 233, 175))])
    if preset == "countdown_beep":
        return tone(0.12 * L, 880 * p, shape="sine", attack=0.003, decay_power=0.6)
    if preset == "countdown_go":
        return tone(0.45 * L, 1320 * p, shape="sine", attack=0.003, decay_power=1.2)
    raise KeyError(preset)


PRESETS = [
    "ui_click", "ui_hover", "ui_open", "ui_close", "ui_error",
    "coin", "pickup", "powerup", "level_up",
    "jump", "land", "dash", "footstep", "splash",
    "swing", "hit", "hit_heavy", "hurt", "death",
    "laser", "shoot", "explosion",
    "magic", "heal", "teleport", "door",
    "countdown_beep", "countdown_go",
]


def write_wav(path, samples, volume):
    peak = max((abs(s) for s in samples), default=0.0) or 1.0
    gain = volume / peak
    fade = min(int(0.004 * RATE), len(samples))  # a few ms of fade-out prevents an end click
    frames = bytearray()
    for i, s in enumerate(samples):
        tail = len(samples) - i
        v = s * gain * (tail / fade if tail < fade else 1.0)
        frames += struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(bytes(frames))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description="Synthesise simple game sound effects to WAV.")
    parser.add_argument("preset", nargs="?", help="preset name, or 'all'")
    parser.add_argument("--out", help="output .wav path (or a directory when preset is 'all')")
    parser.add_argument("--pitch", type=float, default=1.0, help="frequency multiplier")
    parser.add_argument("--length", type=float, default=1.0, help="duration multiplier")
    parser.add_argument("--volume", type=float, default=0.8, help="peak level 0..1")
    parser.add_argument("--seed", type=int, default=1, help="noise seed; change for a different variation")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)

    if args.list or not args.preset:
        print("\n".join(PRESETS))
        return
    if not args.out:
        parser.error("--out is required")

    names = PRESETS if args.preset == "all" else [args.preset]
    for name in names:
        if name not in PRESETS:
            parser.error(f"unknown preset '{name}' (use --list)")
        path = os.path.join(args.out, name + ".wav") if args.preset == "all" else args.out
        samples = build(name, args.pitch, args.length, random.Random(args.seed))
        write_wav(path, samples, args.volume)
        print(f"{path}  {len(samples) / RATE:.2f}s")


main()
