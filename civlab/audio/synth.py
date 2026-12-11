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

    if name == 'unlock':  # discovery: sparkle arpeggio over a soft bass thump
        out = np.zeros(int(1.6 * sr), np.float32)
        for i, f in enumerate((523.25, 659.25, 783.99, 1046.5, 1318.5)): _place(out, _tone(f, 1.2, sr, d=0.45, harm=(1, .3, .12)) * (0.5 - i * 0.05), i * 0.065, sr)
        n = int(0.5 * sr); t = np.arange(n) / sr; _place(out, (np.sin(2 * np.pi * (110 - 40 * t) * t) * _env(n, 0.003, 0.15, sr) * 0.7).astype(np.float32), 0, sr)
        sp = _noise(1.0, sr, 21) * _env(int(sr), 0.01, 0.35, sr); sp = sp - np.convolve(sp, np.ones(8) / 8, 'same'); _place(out, sp * 0.12, 0.05, sr)
        return out / np.abs(out).max() * 0.55
    if name == 'decade':  # decade transition: deep hit + reversed whoosh tail + clock tick
        out = np.zeros(int(2.2 * sr), np.float32); n = int(1.8 * sr); t = np.arange(n) / sr
        _place(out, (np.sin(2 * np.pi * 50 * t) * _env(n, 0.002, 0.5, sr) * 0.9 + np.sin(2 * np.pi * 100 * t) * _env(n, 0.002, 0.2, sr) * 0.3).astype(np.float32), 0.0, sr)
        hiss = np.convolve(_noise(1.2, sr, 31), np.ones(20) / 20, 'same') * np.linspace(0, 1, int(1.2 * sr)) ** 3; _place(out, -hiss[::-1] * 0.5, 0.0, sr)
        for k in range(3): _place(out, _tone(2200, 0.05, sr, d=0.01, harm=(1,)) * 0.25, 0.5 + k * 0.45, sr)
        return out / np.abs(out).max() * 0.7
    if name == 'shatter':  # energy barrier breaking: glassy noise burst + falling tones
        out = np.zeros(int(3.0 * sr), np.float32); n = int(2.5 * sr); t = np.arange(n) / sr
        hp = _noise(2.5, sr, 41); hp = hp - np.convolve(hp, np.ones(6) / 6, 'same'); _place(out, hp * _env(n, 0.002, 0.6, sr) * 0.6, 0, sr)
        for i, f in enumerate((2400, 1900, 3100, 1500, 2700)): _place(out, _tone(f, 1.0, sr, d=0.3, harm=(1, .6)) * 0.18, i * 0.04, sr)
        f = 900 * np.exp(-t * 2) + 60; _place(out, (np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, 0.01, 1.0, sr) * 0.5).astype(np.float32), 0.05, sr)
        return out / np.abs(out).max() * 0.75
    if name == 'bell':  # sad toll
        out = _tone(196, 4.0, sr, d=1.6, a=0.005, harm=(1, .6, .35, .2, .1)) + _tone(293.7, 4.0, sr, d=1.2, harm=(.4,))
        return out / np.abs(out).max() * 0.45
    if name == 'chop':  # axe on wood / pickaxe
        n = int(0.18 * sr); out = _noise(0.18, sr, 51) * _env(n, 0.0008, 0.02, sr) * 0.6 + _tone(180, 0.18, sr, d=0.04, harm=(1, .4)) * 0.5
        return (out / np.abs(out).max() * 0.35).astype(np.float32)
    if name == 'heartbeat':
        out = np.zeros(int(1.0 * sr), np.float32); n = int(0.25 * sr); t = np.arange(n) / sr
        b = (np.sin(2 * np.pi * 55 * t) * _env(n, 0.004, 0.06, sr)).astype(np.float32); _place(out, b, 0, sr); _place(out, b * 0.7, 0.22, sr)
        return out / np.abs(out).max() * 0.6
    if name == 'servo':  # robot movement
        n = int(0.45 * sr); t = np.arange(n) / sr; f = 300 + 500 * np.sin(np.pi * t / 0.45)
        out = np.sign(np.sin(2 * np.pi * np.cumsum(f) / sr)) * _env(n, 0.02, 0.2, sr) * 0.15
        return out.astype(np.float32)
    if name.startswith('music_'):
        return _music(name[6:], sr)
    raise KeyError(name)


def _music(kind, sr):
    """Original procedural music beds (no licensing concerns): mystery / future / tension. ~64 s loops."""
    L = 64.0; n = int(L * sr); t = np.arange(n) / sr; out = np.zeros(n, np.float32)
    rng = np.random.default_rng({'mystery': 1, 'future': 2, 'tension': 3}[kind])
    def pad(freqs, t0, dur, vol):
        m = int(dur * sr); tt = np.arange(m) / sr; env = np.minimum(1, tt / 2.5) * np.minimum(1, (dur - tt) / 2.5)
        x = sum(np.sin(2 * np.pi * f * tt + np.sin(2 * np.pi * 0.2 * tt) * 0.6) + 0.4 * np.sin(2 * np.pi * f * 2.003 * tt) for f in freqs)
        _place(out, (x * env * vol / len(freqs)).astype(np.float32), t0, sr)
    if kind == 'mystery':  # dark minor pads, low pulse, distant bells
        chords = [(110, 130.8, 164.8), (98, 116.5, 146.8), (87.3, 110, 130.8), (92.5, 110, 138.6)]
        for i in range(8): pad(chords[i % 4], i * 8.0, 8.6, 0.28)
        for k in range(int(L / 0.5)):
            pulse = _tone(55, 0.5, sr, d=0.18, a=0.01, harm=(1, .3)) * (0.35 if k % 2 == 0 else 0.15); _place(out, pulse, k * 0.5, sr)
        for k in range(12): _place(out, _tone(rng.choice([659.3, 784, 880, 987.8]), 3.0, sr, d=1.2, harm=(1, .3)) * 0.07, k * 5.3 + 1, sr)
    elif kind == 'future':  # bright synth arpeggios on a steady pulse
        prog = [(220, 277.2, 329.6, 440), (196, 246.9, 293.7, 392), (174.6, 220, 261.6, 349.2), (196, 246.9, 329.6, 392)]
        step = 0.125
        for k in range(int(L / step)):
            ch = prog[int(k * step / 4) % 4]; f = ch[k % 4] * (2 if (k // 4) % 2 else 1)
            m = int(0.2 * sr); tt = np.arange(m) / sr
            saw = 2 * ((f * tt) % 1) - 1; tone = (np.convolve(saw, np.ones(6) / 6, 'same') * _env(m, 0.003, 0.08, sr) * 0.12).astype(np.float32)
            _place(out, tone, k * step, sr)
        for i in range(16): pad([c / 2 for c in prog[i % 4][:3]], i * 4.0, 4.4, 0.25)
        for k in range(int(L / 0.5)):
            m = int(0.3 * sr); tt = np.arange(m) / sr; kick = (np.sin(2 * np.pi * (60 + 90 * np.exp(-tt * 30)) * tt) * _env(m, 0.002, 0.12, sr) * 0.5).astype(np.float32)
            _place(out, kick, k * 0.5, sr)
    else:  # tension: low drone, ticking clock, rising dissonance
        pad((55, 58.3, 82.4), 0, L, 0.5)
        for k in range(int(L / 0.5)): _place(out, _tone(1800 if k % 2 else 1500, 0.04, sr, d=0.012, harm=(1,)) * 0.12, k * 0.5, sr)
        for k in range(int(L / 1.0)):
            m = int(0.3 * sr); tt = np.arange(m) / sr; _place(out, (np.sin(2 * np.pi * 48 * tt) * _env(m, 0.003, 0.09, sr) * 0.45).astype(np.float32), k * 1.0, sr)
        sw = np.sin(2 * np.pi * np.cumsum(220 + 30 * (t / L)) / sr) * (t / L) * 0.06; out += sw.astype(np.float32)
    # gentle reverb-ish smear + normalise
    out = out + 0.35 * np.concatenate([np.zeros(int(0.09 * sr), np.float32), out[:-int(0.09 * sr)]])
    return (out / (np.abs(out).max() + 1e-9) * 0.6).astype(np.float32)
