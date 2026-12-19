"""Builds the clean voice track, an original score (synthesised here, no third-party samples),
UI sound effects, and the final stereo 48 kHz mix. Everything is placed from build/scenes.json."""
import json, os, sys, math, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(os.environ.get('EPDIR', '.')))
from render import FPS, ROOT; SR = 48000; TOTAL = 1500.0; N = int(TOTAL * SR)
sc = json.load(open(f'{ROOT}/build/scenes.json'))
rng = np.random.default_rng(7)

# --------------------------------------------------------------- voice (mono → centred)
voice = np.zeros(N, np.float32)
planned = np.zeros(N, np.float32)   # where narration will sit (used for ducking before the voice exists)
for s in sc:
    if s['vo']: planned[int(s['vo_start'] * SR):int((s['vo_start'] + s['vo_dur']) * SR)] = 1
    if not s.get('vo_file') or not os.path.exists(s['vo_file']): continue
    a, sr = sf.read(s['vo_file'], dtype='float32')
    n_out = int(len(a) * SR / sr)
    a = np.interp(np.linspace(0, len(a) - 1, n_out), np.arange(len(a)), a).astype(np.float32)
    i0 = int(s['vo_start'] * SR); voice[i0:i0 + len(a)] += a[:N - i0]
peak = np.abs(voice).max()
if peak > 0: voice *= 0.5 / peak
os.makedirs(f'{ROOT}/out/audio', exist_ok=True)
HAS_VOICE = peak > 0
if HAS_VOICE: sf.write(f'{ROOT}/out/audio/voice_clean.wav', np.stack([voice, voice], 1), SR, subtype='PCM_24')

# --------------------------------------------------------------- score
t_all = np.arange(N) / SR
def note(f, dur, amp=1., attack=.02, decay=1.2, harm=(1, .35, .12)):
    n = int(dur * SR); t = np.arange(n) / SR
    w = sum(h * np.sin(2 * np.pi * f * (k + 1) * t) for k, h in enumerate(harm))
    env = np.minimum(1, t / attack) * np.exp(-t / decay)
    return (amp * w * env).astype(np.float32)

def pad(freqs, t, amp=.06, lfo=.07):
    out = np.zeros_like(t, dtype=np.float32)
    for k, f in enumerate(freqs):
        ph = rng.uniform(0, 6.28)
        out += np.sin(2 * np.pi * f * t + ph) * (1 + .35 * np.sin(2 * np.pi * lfo * (k + 1) * t + ph))
        out += .3 * np.sin(2 * np.pi * f * 2.002 * t + ph)
    return (amp * out / len(freqs)).astype(np.float32)

def thump(bpm, dur, amp=.5, f0=52):
    n = int(dur * SR); out = np.zeros(n, np.float32); step = 60 / bpm
    k = note(f0, .6, amp, .004, .12, (1, .2)); k2 = note(f0 * .98, .5, amp * .6, .004, .1, (1,))
    tt = 0
    while tt < dur:
        i = int(tt * SR); seg = k[:n - i]; out[i:i + len(seg)] += seg
        i2 = int((tt + step * .28) * SR)
        if i2 < n: seg = k2[:n - i2]; out[i2:i2 + len(seg)] += seg
        tt += step
    return out

def plucks(scale, dur, every=1.6, amp=.12, decay=1.6):
    n = int(dur * SR); out = np.zeros(n, np.float32); tt = .4
    while tt < dur:
        f = scale[rng.integers(len(scale))]; i = int(tt * SR)
        p = note(f, 4.0, amp * rng.uniform(.6, 1), .01, decay, (1, .25, .08, .04)); seg = p[:n - i]; out[i:i + len(seg)] += seg
        tt += every * rng.uniform(.7, 1.4)
    return out

A2, C3, E3, G3, A3, B3, C4, D4, E4, G4, A4 = 110, 130.81, 164.81, 196, 220, 246.94, 261.63, 293.66, 329.63, 392, 440
F2, F3, Bb2 = 87.31, 174.61, 116.54
def state_audio(state, dur):
    t = np.arange(int(dur * SR)) / SR
    if state == 'pulse':
        return pad([A2, E3, C4], t, .05) + thump(72, dur, .30)
    if state == 'tension':
        return pad([A2, Bb2, E3, A3], t, .055, .11) + thump(84, dur, .26) + pad([E4 * 2], t, .008, .3)
    if state == 'human':
        return pad([F2, C3, A3, E4], t, .045) + plucks([C4, D4, E4, G4, A4], dur, 1.8, .07)
    if state == 'end':
        return pad([F2, C3, F3, A3], t, .04, .05) + plucks([C4, E4, G4, A4], dur, 3.2, .045, 2.4)
    return np.zeros(len(t), np.float32)

# cue list from scenes
cues = []
for s in sc:
    if s['m']:
        t0 = s['start_f'] / FPS
        if s['m'] == 'cut':   # cut exactly on "sued" — the last word of the line
            t0 = s['vo_start'] + s['vo_dur'] * .78; cues.append((t0, 'silence', 0.03)); continue
        cues.append((t0, s['m'], 0.6 if s['m'] != 'silence' else 0.35))
cues.sort()
music = np.zeros(N, np.float32)
for k, (t0, st, xf) in enumerate(cues):
    t1 = cues[k + 1][0] if k + 1 < len(cues) else TOTAL
    if st == 'silence': continue
    a = state_audio(st, t1 - t0 + 1.0)
    fi = int(1.2 * SR); a[:fi] *= np.linspace(0, 1, fi)
    nxt_x = cues[k + 1][2] if k + 1 < len(cues) else 1.5
    fo = int(max(.03, nxt_x) * SR); end = int((t1 - t0) * SR)
    a = a[:end + fo]; a[end:end + fo] *= np.linspace(1, 0, len(a[end:end + fo]))
    i0 = int(t0 * SR); music[i0:i0 + len(a)] += a[:N - i0]
# final 3 s: let the score ring out into room tone
music[-int(4 * SR):] *= np.linspace(1, 0, int(4 * SR)) ** 1.5

# --------------------------------------------------------------- sfx
sfx = np.zeros(N, np.float32)
def place(sig, t, g=1.):
    i = int(t * SR); seg = sig[:N - i]; sfx[i:i + len(seg)] += g * seg
pop = note(880, .18, .22, .002, .035, (1, .5)); pop[:5760] += note(1320, .12, .08, .002, .025, (1,))
for s in sc:
    v = s['v']
    if v['t'] == 'msg':
        nb = len(v['bubbles']); n = s['frames']
        gap = min(int(2.2 * FPS), max(int(1.0 * FPS), (n - 12) // max(1, nb)))
        for i in range(nb): place(pop, (s['start_f'] + 6 + i * gap) / FPS, .9)
# room tone under the last scene
last = sc[-1]; t0 = last['start_f'] / FPS
nz = rng.normal(0, 1, N - int(t0 * SR)).astype(np.float32)
k = np.ones(400, np.float32) / 400; nz = np.convolve(nz, k, 'same') * .06
nz *= np.minimum(1, np.arange(len(nz)) / (2 * SR))
sfx[int(t0 * SR):] += nz

# --------------------------------------------------------------- ducking + mix
if HAS_VOICE:
    env = np.abs(voice); win = int(.25 * SR)
    env = np.convolve(env, np.ones(win, np.float32) / win, 'same')
    speech = np.clip(env / 0.02, 0, 1)
else:
    speech = planned
duck = 1 - .72 * speech                                   # ≈ −11 dB under speech
sm = int(.15 * SR); duck = np.convolve(duck, np.ones(sm, np.float32) / sm, 'same')
music_d = music * duck * 0.9
L = voice + music_d * 1.0 + sfx
R = voice + music_d * 0.96 + sfx
# gentle stereo width for the score
R[1:] += music_d[:-1] * 0.04
mix = np.stack([L, R], 1)
mix /= max(1e-6, np.abs(mix).max()) / 0.7
sf.write(f'{ROOT}/out/audio/mix_prenorm.wav', mix, SR, subtype='PCM_24')
sf.write(f'{ROOT}/out/audio/music_stem.wav', np.stack([music_d, music_d], 1), SR, subtype='PCM_24')
sf.write(f'{ROOT}/out/audio/sfx_stem.wav', np.stack([sfx, sfx], 1), SR, subtype='PCM_24')

# two-pass loudness normalisation: target −15 LUFS integrated, true peak ≤ −1.5 dBTP
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{ROOT}/out/audio/mix_prenorm.wav', '-af',
                    f'loudnorm=I={-15 if HAS_VOICE else -24}:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
js = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
af = (f"loudnorm=I={-15 if HAS_VOICE else -24}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{ROOT}/out/audio/mix_prenorm.wav', '-af', af + ',aresample=48000',
                '-ar', '48000', '-c:a', 'pcm_s24le', '-t', '1500', f'{ROOT}/out/audio/mix_final.wav'], check=True)
print('mix ok', js['input_i'], js['input_tp'])
