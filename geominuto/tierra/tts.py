# -*- coding: utf-8 -*-
import os, hashlib, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))

D = os.path.join(HERE, 'tts', 'cache')
os.makedirs(D, exist_ok=True)
SR = 24000
VOICE = {
 'N':  dict(v='em_alex', speed=0.97, pitch=0.0),
 'EU': dict(v='em_santa', speed=1.0, pitch=1.0),
 'AS': dict(v='em_alex', speed=1.07, pitch=3.5),
 'AF': dict(v='em_alex', speed=0.94, pitch=-3.0),
 'NA': dict(v='em_santa', speed=1.0, pitch=-2.5),
 'SA': dict(v='ef_dora', speed=1.07, pitch=1.5),
 'OC': dict(v='ef_dora', speed=0.9, pitch=-2.0),
 'AN': dict(v=('em_alex', 'ef_dora'), speed=0.85, pitch=-1.5, echo=True),
}
_k = None

def key(who, text):
    v = VOICE[who]
    return hashlib.md5(json.dumps([who, text, v], sort_keys=True, default=str).encode()).hexdigest()[:16]

def paths(who, text):
    k = key(who, text)
    return os.path.join(D, k + '.wav'), os.path.join(D, k + '.json')

def generate(who, text):
    global _k
    import numpy as np, soundfile as sf
    wav, js = paths(who, text)
    if os.path.exists(js):
        return
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(HERE, 'tts', 'kokoro-v1.0.onnx'), os.path.join(HERE, 'tts', 'voices-v1.0.bin'))
    v = VOICE[who]
    if isinstance(v['v'], tuple):
        style = 0.5 * _k.get_voice_style(v['v'][0]) + 0.5 * _k.get_voice_style(v['v'][1])
    else:
        style = v['v']
    samples, sr = _k.create(text, voice=style, speed=v['speed'], lang='es')
    samples = np.asarray(samples, dtype=np.float32)
    # recortar silencios de los extremos
    thr = 0.01
    idx = np.where(np.abs(samples) > thr)[0]
    if len(idx):
        samples = samples[max(0, idx[0] - 600): idx[-1] + 1800]
    tmp = wav + '.raw.wav'
    sf.write(tmp, samples, sr)
    flt = []
    if abs(v['pitch']) > 0.01:
        flt.append('rubberband=pitch=%.5f:formant=preserved' % (2 ** (v['pitch'] / 12)))
    if v.get('echo'):
        flt.append('aecho=0.8:0.6:60|120:0.25|0.12')
    flt.append('highpass=f=70')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', ','.join(flt), '-ar', str(SR), '-ac', '1', wav], check=True)
    os.remove(tmp)
    a, _ = sf.read(wav)
    a = a / (np.max(np.abs(a)) + 1e-6) * 0.92
    sf.write(wav, a.astype(np.float32), SR)
    d = len(a) / SR
    hop = SR // 30
    n = int(np.ceil(len(a) / hop))
    rms = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    ref = np.percentile(rms, 90) + 1e-6
    env = np.clip((rms / ref - 0.12) / 0.8, 0, 1)
    env = np.convolve(env, [0.25, 0.5, 0.25], mode='same')
    json.dump(dict(d=d, env=[round(float(x), 3) for x in env]), open(js, 'w'))

class TTS:
    def __init__(self, dry=False):
        self.dry = dry
        self.requests = []
    def __call__(self, who, text):
        wav, js = paths(who, text)
        if os.path.exists(js):
            j = json.load(open(js))
            return wav, j['d'], j['env']
        if self.dry:
            self.requests.append((who, text))
            d = max(0.8, len(text) / 15.0 / VOICE[who]['speed'])
            return wav, d, [0.5] * int(d * 30)
        generate(who, text)
        j = json.load(open(js))
        return wav, j['d'], j['env']

if __name__ == '__main__':
    import sys
    reqs = json.load(open(sys.argv[1]))
    part, nparts = int(sys.argv[2]), int(sys.argv[3])
    for i, (who, text) in enumerate(reqs):
        if i % nparts == part:
            generate(who, text)
            print(i, who, text[:40], flush=True)
