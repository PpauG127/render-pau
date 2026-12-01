# Audio del Short SPEAR vs KNIFE: música épica CC0 + efectos de golpes, bloqueos, KO, latido en cámara lenta
import json, os, subprocess, numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
J = json.load(open('battle_audio.json')); D = J['dur']; L = int((D + 1) * SR)
rng = np.random.default_rng(5)
def lp(x, f): b, a = butter(2, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, x)
def T(d): return np.arange(int(d * SR)) / SR
def load(name, off=0):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-i', HERE + '../music/' + name, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768; return x * (0.12 / max(np.sqrt(np.mean(x ** 2)), 1e-4))
fx = np.zeros(L)
def add(s, t, v):
    i = int(t * SR); n = min(len(s), L - i)
    if i >= 0 and n > 0: fx[i:i + n] += s[:n] * v
def stab(dmg):
    t = T(0.35); body = np.sin(2 * np.pi * (180 + 900 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
    return body + hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 40) * 0.6 + (np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6) * min(1.5, dmg / 20))
def clang():
    t = T(0.6); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(1320, 9), (2150, 12), (3480, 16), (870, 7)]) * 0.35 + hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 60) * 0.5
def thud(): t = T(0.2); return np.sin(2 * np.pi * (140 * np.exp(-t * 10) + 60) * t) * np.exp(-t * 20)
def boom(): t = T(2.0); return np.sin(2 * np.pi * (60 - 20 * t) * t) * np.exp(-t * 2.2) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 3) * 0.8
def heart():
    t = T(0.6); b = lambda t0: np.where(t > t0, np.sin(2 * np.pi * 52 * (t - t0)) * np.exp(-(t - t0) * 22), 0); return b(0) + 0.75 * b(0.2)
def slowdrop(): t = T(1.4); return np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 2.2) + 35) / SR) * np.exp(-t * 1.6) * 0.8
def chime(f): t = T(1.2); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 4)
def whoosh(): t = T(0.5); return lp(hp(rng.standard_normal(len(t)), 500), 3500) * np.sin(np.pi * t / 0.5) ** 2 * 0.6
last_bump = -9
for e in J['ev']:
    t, ty = e['t'], e['type']
    if ty == 'hit': add(stab(e['dmg']), t, 0.35 + min(0.4, e['dmg'] / 120))
    elif ty == 'parry': add(clang(), t, 0.28)
    elif ty == 'bump' and t - last_bump > 0.15: add(thud(), t, 0.12); last_bump = t
    elif ty == 'ko': add(boom(), t, 0.8); add(clang(), t, 0.3)
    elif ty == 'heart': add(heart(), t, 0.6)
    elif ty == 'slowmo': add(slowdrop(), t, 0.4)
    elif ty in ('vs', 'go'): add(boom(), t, 0.45); add(whoosh(), t - 0.2, 0.4)
    elif ty == 'win': [add(chime(f), t + 0.09 * k, 0.2) for k, f in enumerate([523.3, 659.3, 784, 1046.5])]
# música: épica durante el combate, se corta un instante en la cámara lenta
mus = np.zeros((L, 2), np.float32)
x = load('battleground.ogg', 0)
while len(x) < L: x = np.concatenate([x, x])
mus[:] = x[:L]
slow = next(e['t'] for e in J['ev'] if e['type'] == 'slowmo'); ko = next(e['t'] for e in J['ev'] if e['type'] == 'ko')
env = np.ones(L); a, b = int(slow * SR), int((ko + 0.1) * SR); env[a:b] = np.linspace(1, 0.25, b - a); env[b:] = 0.25
w = next(e['t'] for e in J['ev'] if e['type'] == 'win'); c = int(w * SR); env[c:] = np.minimum(1, np.linspace(0.25, 3, L - c))
f = int(1.0 * SR); env[-f:] *= np.linspace(1, 0, f)
mix = mus * 0.55 * env[:, None] + fx[:, None]
pk = np.percentile(np.abs(mix), 99.7); mix = np.tanh(mix * (0.75 / max(pk, 1e-4))) * 0.95
mix = mix[: int(D * SR)]
wavfile.write('battle.wav', SR, (mix * 32767).astype(np.int16)); print('ok', D)
