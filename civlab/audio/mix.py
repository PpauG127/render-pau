"""Mixes the soundtrack of an episode from a cue sheet (engine/node/cli.ts cues ...).
Usage: python civlab/audio/mix.py cues.json out.wav
- Ambience beds (sea / wind / rain) follow the camera distance.
- Event SFX are placed with gain + stereo pan.
- Music playlist loops with crossfades and ducks under narration.
Only numpy + ffmpeg are required."""
import json, os, subprocess, sys
import numpy as np
from synth import make

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
LIB = json.load(open(os.path.join(HERE, 'library.json')))
_cache = {}

def load(path):
    """Decode any audio file to float32 stereo at SR."""
    if path in _cache: return _cache[path]
    if path.startswith('synth:'):
        m = make(path[6:], SR); a = np.stack([m, m], 1)
    else:
        full = path if os.path.isabs(path) else os.path.join(ROOT, path)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', full, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    _cache[path] = a
    return a

def looped(a, n, xf=SR * 2):
    """Repeat a clip to n samples with crossfades."""
    if len(a) >= n: return a[:n].copy()
    out = np.zeros((n, 2), np.float32); pos = 0; xf = min(xf, len(a) // 3)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    while pos < n:
        seg = a.copy()
        if pos > 0: seg[:xf] *= ramp
        seg[-xf:] *= ramp[::-1]
        m = min(len(seg), n - pos); out[pos:pos + m] += seg[:m]; pos += len(a) - xf
    return out

def envelope(points, key, n):
    t = np.array([p['t'] for p in points]); v = np.array([p.get(key, 0) for p in points], np.float32)
    return np.interp(np.arange(n) / SR, t, v).astype(np.float32)[:, None]

def main(cues_path, out_path):
    cs = json.load(open(cues_path)); n = int(cs['duration'] * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    # ambience
    amb = cs['ambience']
    for key, gain in (('sea', 0.22), ('wind', 0.12), ('rain', 0.35), ('night', 0.3)):
        if any(p.get(key, 0) > 0 for p in amb):
            mix += looped(load(LIB['ambience'][key]), n) * envelope(amb, key, n) * gain
    # events
    sfx = np.zeros((n, 2), np.float32)
    for e in cs['events']:
        src = LIB['sfx'].get(e['sfx'], e['sfx'])
        a = load(src); i = int(e['t'] * SR); m = min(len(a), n - i)
        if m <= 0 or i < 0: continue
        pan = e.get('pan', 0); gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        sfx[i:i + m] += a[:m] * np.array([gl, gr], np.float32) * 1.41 * e['gain']
    mix += sfx * 0.9
    # narration + ducking
    duck = np.ones((n, 1), np.float32)
    nar = None
    if cs.get('narration'): nar = load(os.path.join(cs['episodeDir'], cs['narration']))
    if cs.get('narrationClips'):  # [{t, file, gain}] placed one by one
        nar = np.zeros((n, 2), np.float32)
        for c in cs['narrationClips']:
            p = os.path.join(cs['episodeDir'], c['file'])
            if not os.path.exists(p): continue
            a = load(p); i = int(c['t'] * SR); m2 = min(len(a), n - i)
            if m2 > 0 and i >= 0: nar[i:i + m2] += a[:m2] * c.get('gain', 1.0)
    if nar is not None:
        m = min(len(nar), n)
        mix[:m] += nar[:m] * 1.0
        rms = np.sqrt(np.convolve((nar[:m] ** 2).mean(1), np.ones(SR // 10) / (SR // 10), 'same'))
        d = 1 - 0.55 * np.clip(rms / 0.05, 0, 1)
        k = np.ones(SR // 4) / (SR // 4); duck[:m, 0] = np.convolve(d, k, 'same')
    # music
    music = cs.get('music')
    if cs.get('musicPlan'):  # [{t, track, vol}] sections with 2.5 s crossfades; track null = silence
        plan = cs['musicPlan']; mus = np.zeros((n, 2), np.float32)
        for i, sec in enumerate(plan):
            t0 = sec['t']; t1 = plan[i + 1]['t'] if i + 1 < len(plan) else cs['duration'] + 1
            if not sec.get('track'): continue
            xf = sec.get('xf', 2.5); a0 = max(0, int((t0 - xf / 2) * SR)); a1 = min(n, int((t1 + xf / 2) * SR))
            if a1 - a0 < SR: continue  # section starts after the end of the video
            src = load(sec['track']); seg = looped(src[int(sec.get('offset', 0) * SR):] if sec.get('offset') else src, a1 - a0, SR * 2)
            k = np.ones(a1 - a0, np.float32); r = int(xf * SR)
            if t0 > 0: k[:r] = np.linspace(0, 1, min(r, len(k)))[:len(k[:r])]
            if i + 1 < len(plan): k[-r:] = np.minimum(k[-r:], np.linspace(1, 0, min(r, len(k))))
            mus[a0:a1] += seg * k[:, None] * sec.get('vol', 1.0)
        mix += mus * duck * cs.get('musicVolume', 0.3)
        music = None
    if music:
        tracks = LIB['playlists'].get(music, [music]) if not str(music).endswith(('.ogg', '.mp3', '.wav', '.m4a')) else [music]
        mus = np.concatenate([load(tk) for tk in tracks]) if len(tracks) > 1 else load(tracks[0])
        mus = looped(mus, n, SR * 3)
        fade = np.minimum(1, np.arange(n) / (SR * 1.5))[:, None] * np.minimum(1, (n - SR - np.arange(n)) / (SR * 3)).clip(0, 1)[:, None]
        mix += mus * fade * duck * cs.get('musicVolume', 0.3)
    # master: gentle soft-clip + loudness normalisation (~-15 LUFS by RMS proxy)
    rms = np.sqrt((mix ** 2).mean()) + 1e-9
    mix *= min(4.0, 0.125 / rms)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    mix = mix[:int(cs['duration'] * SR)]
    pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', out_path], input=pcm.tobytes(), check=True)
    print(f'mixed {len(cs["events"])} cues, {cs["duration"]:.1f}s -> {out_path}')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
