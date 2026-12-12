#!/usr/bin/env python3
"""Market Morning. An original ten-second stereo score, synthesised offline.

Run python3 score.py output.wav or call write_wav(path). Standard library only.
Tempo 120 BPM. Five bars in G, resolving as the closing shot arrives at 8 s.
"""
import argparse
from array import array
from math import cos, exp, pi, sin, sqrt, tanh, tau
from random import Random
import sys
import wave

RATE = 48_000
FRAMES = RATE * 10
BEAT = 0.5


def tone(midi, length, voice):
    """Render a damped note. Frequencies are equal-tempered at A4 = 440 Hz."""
    omega = tau * 440 * 2 ** ((midi - 69) / 12)
    for i in range(round(RATE * length)):
        t = i / RATE
        p = omega * t
        release = min(1.0, (length - t) / 0.060)
        if voice == "bass":
            # Round picked bass, with enough second harmonic for small speakers.
            p += 0.37 * (1 - exp(-90 * t))
            sound = sin(p) + 0.38 * sin(2 * p) + 0.22 * exp(-6 * t) * sin(3 * p)
            yield sound * min(1.0, t / 0.006) * release * exp(-2.2 * t)
        elif voice == "keys":
            # The tine attack decays before the gently detuned body.
            a = sin(p + 0.42 * exp(-8 * t) * sin(2.001 * p))
            b = sin(1.0021 * p) + 0.13 * sin(2.004 * p)
            yield (0.66 * a + 0.34 * b) * min(1.0, t / 0.012) * release * exp(-2.35 * t)
        else:
            p += 0.13 * sin(tau * 5.2 * t) * min(1.0, t * 3)
            pluck = 0.35 * sin(2 * p) + 0.14 * sin(3.003 * p) + 0.09 * sin(5.01 * p)
            sound = sin(p) + exp(-12 * t) * pluck
            yield sound * min(1.0, t / 0.004) * release * exp(-4.3 * t)


def kick():
    for i in range(round(0.31 * RATE)):
        t = i / RATE
        phase = tau * (56 * t + 2.4 * (1 - exp(-42 * t)))
        yield sin(phase) * min(1.0, t / 0.002) * exp(-15 * t)


def texture(rng, length, low, high, shape="brush"):
    """Shape filtered noise for brushes, paper and the final whip-pan."""
    slow = fast = 0.0
    count = round(RATE * length)
    for i in range(count):
        u, t = i / count, i / RATE
        if shape == "sweep":
            # The filtered rush peaks just ahead of the downbeat.
            sweep = 0.25 + 0.75 * sin(pi * u) ** 2
            env = sin(pi * u) ** 3
        elif shape == "paper":
            sweep = 1.0
            env = sin(pi * u) * (0.65 + 0.35 * sin(170 * t + 3 * sin(75 * t)))
        else:
            sweep = 1.0
            env = min(1.0, t / 0.003) * exp(-5 * u) * (1 - u)
        noise = rng.uniform(-1, 1)
        slow += (1 - exp(-tau * low * sweep / RATE)) * (noise - slow)
        fast += (1 - exp(-tau * high * sweep / RATE)) * (noise - fast)
        yield (fast - slow) * env


def compose():
    rng = Random(197)
    left, right = (array("d", [0.0]) * FRAMES for _ in range(2))

    def mix(beat, samples, gain, pan=0.0):
        start = round(beat * BEAT * RATE)
        l, r = gain * sqrt(1 - pan), gain * sqrt(1 + pan)
        for i, sample in enumerate(samples, start):
            if i >= FRAMES:
                break
            left[i] += l * sample
            right[i] += r * sample

    # Cmaj9, Bm7, E7, Am9, D13, G6/9. Each voicing shares notes with its neighbours.
    chords = [
        (0,  (52, 55, 59, 62)), (4, (50, 54, 57, 62)), (6, (50, 56, 59, 64)),
        (8,  (48, 55, 59, 64)), (12, (48, 54, 59, 64)), (16, (50, 55, 59, 64, 69)),
    ]
    for beat, notes in chords:
        strikes = [(0, 1.18, 0.102)]
        if beat in (0, 8, 12):
            strikes += [(1.56, 0.47, 0.057), (2.68, 0.70, 0.078)]
        elif beat == 16:
            strikes = [(0, 1.91, 0.108)]
        for offset, length, gain in strikes:
            for j, note in enumerate(notes):
                mix(beat + offset + j * 0.016, tone(note, length, "keys"),
                    gain, -0.5 + 0.22 * j)

    # A two-note pickup returns as a longer phrase over the full bicycle.
    melody = [
        (0.54, 74, 0.42), (1.55, 76, 0.29), (2.06, 79, 0.76),
        (4.52, 78, 0.42), (5.54, 74, 0.26), (6.05, 71, 0.62),
        (8.54, 74, 0.42), (9.55, 76, 0.29), (10.05, 79, 0.68),
        (11.54, 83, 0.37), (12.52, 81, 0.61), (14.03, 78, 0.49),
        (15.54, 74, 0.24), (16.05, 79, 1.52),
    ]
    for beat, note, length in melody:
        mix(beat, tone(note, length, "pluck"), 0.116, 0.14)

    # Short stereo reflections on pitched instruments only.
    for delay, gain in ((0.039, 0.105), (0.073, 0.071), (0.375, 0.117)):
        n = round(delay * RATE)
        for i in range(FRAMES - 1, n - 1, -1):
            left[i] += gain * right[i - n]
            right[i] += gain * left[i - n]

    for beat, note, duration in [
        (0, 36, 0.68), (1.55, 43, 0.38), (2.65, 36, 0.53), (3.55, 38, 0.21),
        (4, 35, 0.69), (5.56, 42, 0.21), (6, 40, 0.63), (7.55, 35, 0.21),
        (8, 33, 0.68), (9.55, 40, 0.35), (10.65, 45, 0.51), (11.55, 37, 0.22),
        (12, 38, 0.66), (13.55, 45, 0.36), (14.65, 38, 0.44), (16, 31, 1.62),
    ]:
        mix(beat, tone(note, duration, "bass"), 0.235)

    for beat in (0, 2.53, 4, 6, 7.53, 8, 10.53, 12, 14, 16):
        mix(beat, kick(), 0.32)
    for beat in (1, 3, 5, 7, 9, 11, 13, 15):
        mix(beat + 0.026, texture(rng, 0.19, 800, 7200), 0.33, -0.14)
        mix(beat + 0.025, tone(62, 0.088, "pluck"), 0.065, -0.14)
    for beat in range(16):
        mix(beat + 0.54, texture(rng, 0.134, 4200, 12600), rng.uniform(0.13, 0.18), 0.32)
        if 3 < beat < 15:
            mix(beat + 0.02, texture(rng, 0.083, 4200, 11600), 0.082, -0.25)

    mix(4.44, texture(rng, 0.28, 450, 4700, "paper"), 0.104, 0.2)
    mix(15.43, texture(rng, 0.44, 240, 2400, "sweep"), 0.28, -0.58)
    mix(15.60, texture(rng, 0.42, 260, 3100, "sweep"), 0.29, 0.58)
    return left, right


def write_wav(path):
    left, right = compose()
    for channel in (left, right):
        for i in range(FRAMES):
            fade = min(1.0, i / 192, (FRAMES - 1 - i) / 16_800)
            channel[i] = tanh(channel[i] * 1.48) * fade
    scale = 0.60 * 32767 / max(max(map(abs, channel)) for channel in (left, right))
    pcm = array("h", (round(value * scale) for pair in zip(left, right) for value in pair))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 2, RATE, FRAMES, "NONE", "not compressed"))
        out.writeframes(pcm.tobytes())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", help="Path to a new WAV file")
    write_wav(cli.parse_args().output)
