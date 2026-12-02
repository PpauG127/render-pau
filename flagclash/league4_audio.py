import json, subprocess, numpy as np
from scipy.signal import butter, lfilter, fftconvolve
from scipy.io import wavfile
SR = 44100
J = json.load(open('league4_audio.json')); D = J['dur']; L = int(D * SR) + SR
rng = np.random.default_rng(3)
import os
MUS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music') + '/'
def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', MUS + name, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
    rms = np.sqrt(np.mean(x ** 2)); return x * (0.12 / max(rms, 1e-4))   # igualar sonoridad
def lp(x, f, o=2): b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def T(d): return np.arange(int(d * SR)) / SR

# bloques de música: [inicio, fin, pista, volumen]
seg = J['seg']; S = lambda typ, gi=None: next(s for s in seg if s['type'] == typ and (gi is None or s.get('gi') == gi))
P = [x for x in seg if x['type'] == 'play']; EL = [x for x in seg if x['type'] == 'elim']
trk = {'laser': 'massive_hunt.ogg@0', 'track': 'battle_wolfgang.ogg@0', 'rings': 'battleground.ogg@0', 'funnel': 'dramatic_boss.ogg@0', 'spikes': 'dramatic_boss.ogg@0', 'race': 'battle_wolfgang.ogg@40', 'bomb': 'massive_hunt.ogg@8', 'royale': 'battleground.ogg@45', 'hill': 'battle_wolfgang.ogg@75', 'floor': 'dramatic_boss.ogg@12', 'spinner': 'battleground.ogg@20', 'duel': 'epic_endgame.ogg@0', 'cups': 'battle_wolfgang.ogg@0'}
blocks = [(0, P[0]['t0'], 'legend_will_rise.ogg@0', 1.0)]
for k, p in enumerate(P):
    end = p['t0'] + p['dur']
    blocks.append((p['t0'], end, trk[p['key']], 1.0))
    nxt = P[k + 1]['t0'] if k + 1 < len(P) else D
    if nxt > end: blocks.append((end, nxt, ('legend_will_rise.ogg@%d' % (20 + 7 * k % 40)) if k + 1 < len(P) else 'legend_will_rise.ogg@0', 0.6 if k + 1 < len(P) else 0.95))
music = np.zeros((L, 2), np.float32); XF = 0.8
for a, b, name, vol in blocks:
    name, off = name.split('@'); x = load(name); x = x[int(float(off) * SR):] if int(float(off) * SR) < len(x) - SR * 5 else x; n = int((b - a + XF) * SR)
    while len(x) < n: x = np.concatenate([x, x])
    x = x[:n].copy(); fi = int(XF * SR)
    x[:fi] *= np.linspace(0, 1, fi)[:, None]; x[-fi:] *= np.linspace(1, 0, fi)[:, None]
    i0 = max(0, int((a - XF / 2) * SR)); j = min(L, i0 + n); music[i0:j] += x[: j - i0] * vol

fx = np.zeros(L)
def add(sig, t, v):
    i = int(t * SR); j = min(L, i + len(sig))
    if 0 <= i < L: fx[i:j] += sig[: j - i] * v
def tone(f, d, dec): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * dec) * np.minimum(1, t / 0.004)
def chime(f): t = T(1.2); return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t * 4) * np.minimum(1, t / 0.004)
def pop(): t = T(0.25); return np.sin(2 * np.pi * (480 * np.exp(-t * 18) + 110) * t) * np.exp(-t * 16)
def whoosh(): t = T(0.5); return lp(hp(rng.standard_normal(len(t)), 500), 3500) * np.sin(np.pi * t / 0.5) ** 2 * 0.6
def heart():
    t = T(0.6); b = lambda t0: np.where(t > t0, np.sin(2 * np.pi * 52 * (t - t0)) * np.exp(-(t - t0) * 22), 0)
    return (b(0) + 0.75 * b(0.2)) * 1.0
def slowdrop(): t = T(1.4); return np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 2.2) + 35) / SR) * np.exp(-t * 1.6) * 0.8 + lp(rng.standard_normal(len(t)), 800) * np.exp(-t * 2) * 0.3
def drumroll():
    out = np.zeros(int(1.0 * SR)); tt = 0.0; k = 0
    while tt < 0.92:
        n = int(0.06 * SR); hit = hp(lp(rng.standard_normal(n), 5000), 180) * np.exp(-np.arange(n) / SR * 55) * (0.35 + 0.65 * tt / 0.92)
        i = int(tt * SR); out[i:i + n] += hit[: len(out) - i]; tt += max(0.035, 0.11 - tt * 0.09); k += 1
    return out
def impact(): t = T(1.6); return np.sin(2 * np.pi * (50 - 12 * t) * t) * np.exp(-t * 3) + lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 5) * 0.5
for e in J['ev']:
    ty, t = e['type'], e['t']
    if ty == 'seg' and e['seg'] not in ('open',): add(whoosh(), t - 0.1, 0.35)
    elif ty == 'beep': add(tone(880, 0.25, 12), t, 0.25)
    elif ty == 'go': add(tone(1318.5, 0.5, 6), t, 0.3)
    elif ty == 'elim': add(pop(), t, 0.22)
    elif ty == 'cross': add(chime([880, 1046.5, 1318.5][e.get('ring') or 0]), t, 0.12)
    elif ty == 'finish' and (e.get('place') or 99) <= 3: add(chime([1318.5, 1046.5, 880][e['place'] - 1]), t, 0.22)
    elif ty == 'bumper': pass
    elif ty == 'heart': add(heart(), t, 0.55)
    elif ty == 'slowmo': add(slowdrop(), t, 0.35)
    elif ty == 'drumroll': add(drumroll(), t, 0.22)
    elif ty == 'win': add(impact(), t, 0.5); [add(chime(f), t + 0.08 * k, 0.15) for k, f in enumerate([523.3, 659.3, 784, 1046.5])]
    elif ty == 'tick': add(tone(1500, 0.06, 60), t, 0.08)
    elif ty == 'zap': add(lp(rng.standard_normal(int(0.35 * SR)), 2500) * np.exp(-T(0.35) * 10) + tone(220, 0.35, 8) * 0.6, t, 0.25)
    elif ty == 'cannon': add(impact()[: int(0.6 * SR)] * 0.8 + lp(rng.standard_normal(int(0.6 * SR)), 900) * np.exp(-T(0.6) * 12) * 0.6, t, 0.35)
    elif ty == 'lava': add(lp(hp(rng.standard_normal(int(0.6 * SR)), 2000), 6000) * np.exp(-T(0.6) * 5) * 0.4, t, 0.25)
    elif ty == 'crack': add(lp(rng.standard_normal(int(0.25 * SR)), 1500) * np.exp(-T(0.25) * 18) + tone(140, 0.25, 15), t, 0.2)
    elif ty == 'warn': add(tone(990, 0.08, 40), t, 0.06)
    elif ty == 'spike': add(impact(), t, 0.12)
    elif ty == 'stamp': add(impact()[: int(0.5 * SR)] * 0.7, t, 0.3); add(tone(180, 0.3, 14), t, 0.3)
    elif ty == 'escape': add(chime(1318.5), t, 0.08)
    elif ty == 'boing': add(tone(330, 0.3, 9) * np.sin(2 * np.pi * 6 * T(0.3) + 1) , t, 0.05)
    elif ty == 'full': [add(tone(660, 0.18, 12), t + k * 0.2, 0.18) for k in range(3)]
    elif ty == 'round': add(whoosh(), t, 0.3)
    elif ty == 'drop': x_ = T(0.6); add(np.sin(2 * np.pi * np.cumsum(900 - 700 * x_ / 0.6) / SR) * np.exp(-x_ * 4), t, 0.15)
    elif ty == 'shoot': add(lp(rng.standard_normal(int(0.2 * SR)), 2500) * np.exp(-T(0.2) * 25) + tone(180, 0.2, 20), t, 0.2)
    elif ty == 'bull': [add(chime(f), t + 0.06 * k, 0.16) for k, f in enumerate([1046.5, 1318.5, 1568])]
    elif ty == 'hit': add(tone(260, 0.2, 18) + lp(rng.standard_normal(int(0.2 * SR)), 800) * np.exp(-T(0.2) * 30) * 0.5, t, 0.22)
    elif ty == 'miss': add(lp(hp(rng.standard_normal(int(0.3 * SR)), 1500), 5000) * np.sin(np.pi * T(0.3) / 0.3) ** 2, t, 0.12)
    elif ty == 'bombstart': add(hp(rng.standard_normal(int(0.8 * SR)), 3000) * np.exp(-T(0.8) * 3) * 0.5, t, 0.15)
    elif ty == 'pass': add(tone(1760, 0.07, 50), t, 0.07)
    elif ty == 'boom': add(impact() * 1.2 + lp(rng.standard_normal(int(1.6 * SR)), 1200) * np.exp(-T(1.6) * 4), t, 0.5)
    elif ty == 'splash': add(lp(hp(rng.standard_normal(int(0.7 * SR)), 400), 4000) * np.exp(-T(0.7) * 5), t, 0.3)
    elif ty == 'fall': x_ = T(0.7); add(np.sin(2 * np.pi * np.cumsum(1200 - 900 * x_ / 0.7) / SR) * np.exp(-x_ * 3), t, 0.12)
    elif ty == 'trap': add(tone(110, 0.3, 10), t, 0.12)
    elif ty == 'gate':
        if t - globals().get('_lg', -1) > 0.09: add(tone(1046.5 if e.get('op', 'x2')[0] == 'x' else 880, 0.25, 14), t, 0.06); globals()['_lg'] = t
# público aplaudiendo en el plató (inicio y al decir "Let's GO!")
def applause(t0, dur, dens=260, g=0.05):
    n = int(dur * dens)
    for _ in range(n):
        tt = t0 + rng.random() * dur; env = min(1, (tt - t0) / 0.3, (t0 + dur - tt) / 0.6)
        ln = int(0.018 * SR); c = hp(lp(rng.standard_normal(ln), 5000 + 3000 * rng.random()), 700) * np.exp(-np.arange(ln) / SR * 260)
        i = int(tt * SR)
        if 0 <= i < L - ln: fx[i:i + ln] += c * g * env * (0.4 + 0.6 * rng.random())
applause(0.0, 1.6); applause(12.5, 2.4, 320, 0.06)
ir_n = int(1.5 * SR); ir = lp(rng.standard_normal(ir_n), 4000) * np.exp(-np.arange(ir_n) / SR * 3.5); ir /= np.sqrt(np.sum(ir ** 2))
fx = fx + fftconvolve(fx, ir)[:L] * 0.2
# voz de la Tierra (comentarista): cada frase en su momento, sin solaparse; la música baja mientras habla
voice = np.zeros(L, np.float32); duck = np.ones(L, np.float32)
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
if os.path.exists(HERE + 'voice_lines.json') and os.path.exists('league4_voice.json'):
    VL = json.load(open(HERE + 'voice_lines.json'))['lines']; TL = json.load(open('league4_voice.json')); cache = {}; last = 0
    seen = {}
    TL = [[0.3, '__intro__']] + [r for r in TL if r[0] > 13.5]
    for i, (t, x) in enumerate(TL):
        seen[x] = seen.get(x, 0) + 1; v = VL.get(f'{x}#{seen[x]}')
        if not v: continue
        f, a, b = v
        if f not in cache:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + f, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
            y = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; y = hp(y, 90).astype(np.float32)
            env = np.convolve(np.abs(y), np.ones(int(0.01 * SR)) / int(0.01 * SR), 'same'); thr = np.percentile(env[env > 1e-3], 60); g = np.where(env > thr, (np.maximum(env, 1e-6) / thr) ** (1 / 3.0 - 1), 1.0)   # compresor 3:1
            y = y * g; act = np.abs(y) > 1e-3; cache[f] = y / max(np.sqrt(np.mean(y[act] ** 2)), 1e-4) * 0.16
        c = cache[f][int(a * SR):int(b * SR)].copy(); n = len(c); fd = int(0.015 * SR); c[:fd] *= np.linspace(0, 1, fd); fo = int(0.09 * SR); c[-fo:] *= np.linspace(1, 0, fo) ** 2
        t0 = max(t, last + 0.05); i0 = int(t0 * SR)
        if i0 + n < L: voice[i0:i0 + n] += c; duck[max(0, i0 - int(0.1 * SR)):i0 + n + int(0.2 * SR)] = 0.32; last = t0 + n / SR
    k = int(0.15 * SR); duck = np.convolve(duck, np.ones(k) / k, 'same').astype(np.float32)
    print('voz: frases', len(VL))
mix = music * 0.45 * duck[:, None] + fx[:, None] * 0.8 + (voice * 1.0)[:, None]
mix = mix[: int(D * SR)]
pk = np.percentile(np.abs(mix), 99.7); mix = np.tanh(mix * (0.75 / max(pk, 1e-4))) * 0.95   # limitador: los picos sueltos ya no bajan todo el volumen
f = int(1.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
wavfile.write('league4.wav', SR, (mix * 32767).astype(np.int16)); print('ok', D)
