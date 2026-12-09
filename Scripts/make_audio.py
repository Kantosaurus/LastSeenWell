"""Synthesise the greybox sounds (plain Python + numpy; no downloads) into RawAudio/*.wav.

design/gdd/audio.md: no score; the world's own sounds, quiet. These are placeholders a sound designer
replaces: room tones (loops), footsteps, a soft touch, the phone's key tick and buzz, the send, a thud
(stamp, phone on tiles), pouring, a kettle, the bath filling. Deterministic (fixed seed).
    python3 Scripts/make_audio.py
"""
import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "RawAudio")
rng = np.random.default_rng(2152)


def noise(sec):
    return rng.standard_normal(int(SR * sec))


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)  # one-pole
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-t / max(decay, 1e-4))


def tone(freq, sec, phase=0.0):
    t = np.arange(int(SR * sec)) / SR
    return np.sin(2 * np.pi * freq * t + phase)


def loopable(x, fade=1.0):
    """Crossfade the tail into the head so the loop has no click."""
    n = int(SR * fade)
    head, tail = x[:n], x[-n:]
    w = np.linspace(0, 1, n)
    x = x[:-n].copy()
    x[:n] = head * w + tail * (1 - w)
    return x


# replaced by licensed Envato Elements recordings (docs/third-party-assets.md, Scripts/process_sfx.py): never overwrite them
LICENSED = {"amb_room", "amb_kitchen", "amb_office", "amb_street", "amb_bath", "sfx_bath_fill", "sfx_buzz", "sfx_kettle",
            "sfx_pour", "sfx_send", "sfx_step", "sfx_thud", "sfx_tick", "sfx_use"}


def save(name, x, peak_db):
    if name in LICENSED:
        print("kept licensed", name)
        return
    x = x / (np.max(np.abs(x)) + 1e-9) * (10 ** (peak_db / 20))
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    print("wrote", name, f"{len(x) / SR:.1f}s")


# --- room tones (loops) ---
save("amb_room", loopable(lowpass(noise(21), 300) + 0.15 * tone(50, 21) + 0.05 * tone(100, 21)), -26)
save("amb_kitchen", loopable(lowpass(noise(21), 400) + 0.35 * tone(100, 21) + 0.12 * tone(200, 21) + 0.05 * tone(300, 21)), -24)
save("amb_office", loopable(lowpass(highpass(noise(21), 150), 1800) * 0.8 + 0.25 * tone(60, 21) + 0.1 * tone(120, 21)), -22)
swell = 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(int(SR * 31)) / SR / 7.0) ** 2
save("amb_street", loopable(lowpass(noise(31), 250) * swell + 0.2 * lowpass(noise(31), 900)), -20)
water = highpass(lowpass(noise(21), 5000), 400) * (0.85 + 0.15 * np.abs(lowpass(noise(21), 8)) * 10)
save("amb_bath", loopable(water), -18)

# --- one-shots ---
n = int(SR * 0.16)
save("sfx_step", lowpass(noise(0.16), 900) * env(n, 0.004, 0.035) + 0.4 * tone(70, 0.16) * env(n, 0.002, 0.03), -12)
n = int(SR * 0.08)
save("sfx_use", (0.5 * tone(880, 0.08) + 0.5 * highpass(noise(0.08), 2000)) * env(n, 0.002, 0.018), -16)
n = int(SR * 0.03)
save("sfx_tick", (highpass(noise(0.03), 3000) + 0.6 * tone(2400, 0.03)) * env(n, 0.0005, 0.004), -14)
buzz = (np.sign(tone(180, 0.5)) * 0.6 + 0.4 * tone(360, 0.5)) * np.r_[np.ones(int(SR * 0.18)), np.zeros(int(SR * 0.12)), np.ones(int(SR * 0.2))]
save("sfx_buzz", lowpass(buzz, 1200), -22)
n = int(SR * 0.45)
sweep = highpass(noise(0.45), 1200) * np.sin(np.linspace(0, np.pi, n)) ** 2
save("sfx_send", lowpass(sweep, 6000), -18)
n = int(SR * 0.4)
save("sfx_thud", (0.9 * tone(75, 0.4) + 0.4 * lowpass(noise(0.4), 500)) * env(n, 0.002, 0.07), -8)
n = int(SR * 2.2)
bubbles = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * np.arange(n) / SR * 11)) ** 3
save("sfx_pour", lowpass(highpass(noise(2.2), 500), 3500) * bubbles * env(n, 0.15, 1.6), -16)
n = int(SR * 6.0)
rise = np.linspace(0.1, 1.0, n) ** 2
save("sfx_kettle", lowpass(highpass(noise(6.0), 300), 1500 + 0) * rise + 0.08 * tone(60, 6.0), -18)
n = int(SR * 8.0)
save("sfx_bath_fill", highpass(lowpass(noise(8.0), 4500), 350) * np.minimum(np.arange(n) / (SR * 0.6), 1.0) * np.minimum((n - np.arange(n)) / (SR * 1.5), 1.0), -16)
