"""Procedural sound effects (no licensing concerns). Deterministic: same output every run.
Usage: from synth import make; make('coins', 48000) -> float32 mono array."""
import numpy as np

def _env(n, a, d, sr):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

def _tone(f, dur, sr, d=0.3, a=0.004, harm=(1, .5, .25)):
    n = int(dur * sr); t = np.arange(n) / sr
    s = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm))
    return (s * _env(n, a, d, sr)).astype(np.float32)

def _noise(dur, sr, seed):
    return np.random.default_rng(seed).standard_normal(int(dur * sr)).astype(np.float32)

def _place(out, x, at, sr):
    i = int(at * sr); out[i:i + len(x)] += x[:max(0, len(out) - i)]

def make(name, sr=48000):
    if name == 'coins':  # bright metallic clinks
        out = np.zeros(int(1.2 * sr), np.float32); rng = np.random.default_rng(7)
        for k in range(9):
            f = 2400 + rng.random() * 1800
            _place(out, _tone(f, 0.35, sr, d=0.09, harm=(1, .6, .3, .2)) * (0.6 + 0.4 * rng.random()), k * 0.07 + rng.random() * 0.03, sr)
        return out * 0.35
    if name == 'hammer':  # two wooden knocks
        out = np.zeros(int(0.6 * sr), np.float32)
        for k, at in enumerate((0, 0.22)):
            n = _noise(0.08, sr, 3 + k) * _env(int(0.08 * sr), 0.001, 0.015, sr)
            body = _tone(180 + k * 20, 0.12, sr, d=0.03, harm=(1, .4))
            _place(out, np.pad(n * 0.5, (0, len(body) - len(n))) + body, at, sr)
        return out * 0.6
    if name == 'chime':  # rising arpeggio
        out = np.zeros(int(1.4 * sr), np.float32)
        for k, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
            _place(out, _tone(f, 1.0, sr, d=0.35, harm=(1, .3, .1)), k * 0.08, sr)
        return out * 0.28
    if name == 'fanfare':  # brassy major chord swell
        n = int(2.2 * sr); t = np.arange(n) / sr; out = np.zeros(n, np.float32)
        for f in (261.63, 329.63, 392.0, 523.25):
            saw = sum(np.sin(2 * np.pi * f * h * t) / h for h in range(1, 8))
            out += (saw * np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - 0.6) / 0.6)).astype(np.float32)
        return out / np.abs(out).max() * 0.45
    if name == 'ui':  # soft UI blip
        return _tone(880, 0.18, sr, d=0.05, harm=(1, .2)) * 0.3 + np.pad(_tone(1320, 0.15, sr, d=0.04, harm=(1,)), (int(0.05 * sr), 0))[:int(0.18 * sr)] * 0.2
    if name == 'fire':  # crackle bed
        n = int(4 * sr); rng = np.random.default_rng(11); out = _noise(4, sr, 12) * 0.05
        for i in rng.integers(0, n - 2000, 160): out[i:i + 600] += _noise(600 / sr, sr, int(i))[:600] * np.exp(-np.arange(600) / 80) * 0.6
        return out * np.minimum(1, np.arange(n) / sr / 0.3) * np.minimum(1, (n - np.arange(n)) / sr / 0.8)
    if name == 'horn':  # war horn: low brass swell
        n = int(2.0 * sr); t = np.arange(n) / sr
        f = 110 * (1 + 0.02 * np.minimum(1, t / 0.3))
        saw = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.2 for h in range(1, 10))
        env = np.minimum(1, t / 0.25) * np.exp(-np.maximum(0, t - 1.3) / 0.25)
        return (saw * env / np.abs(saw * env).max() * 0.5).astype(np.float32)
    if name == 'clash':  # sword on shield
        out = _tone(2900, 0.25, sr, d=0.05, harm=(1, .7, .5, .35)) * 0.5
        out += _tone(4170, 0.25, sr, d=0.04, harm=(1, .4)) * 0.3
        out[:int(0.01 * sr)] += _noise(0.01, sr, 4) * 0.4
        return out / np.abs(out).max() * 0.45
    if name == 'shot':  # rifle crack
        n = int(0.35 * sr); out = _noise(0.35, sr, 6) * _env(n, 0.0005, 0.03, sr) * 0.8
        out += _tone(90, 0.35, sr, d=0.06, harm=(1, .5)) * 0.6
        return out / np.abs(out).max() * 0.5
    if name == 'laser':
        n = int(0.3 * sr); t = np.arange(n) / sr; f = 1800 * np.exp(-t * 9) + 300
        return (np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, 0.002, 0.12, sr) * 0.35).astype(np.float32)
    if name == 'blast':  # explosion
        n = int(1.6 * sr); t = np.arange(n) / sr
        lo = np.convolve(_noise(1.6, sr, 8), np.ones(60) / 60, 'same')
        out = lo * _env(n, 0.002, 0.35, sr) * 2.2 + np.sin(2 * np.pi * 45 * t) * _env(n, 0.002, 0.3, sr) * 0.8
        return (out * 0.6).astype(np.float32)
    raise KeyError(name)
