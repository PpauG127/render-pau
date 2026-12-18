import sys, json, common, tts
import mscenes_a as A
ALLSC = list(A.SCENES)
try:
    import mscenes_b as B; ALLSC += B.SCENES
except ImportError: pass
try:
    import mscenes_c as C; ALLSC += C.SCENES
except ImportError: pass
def build(dry=False, only=None):
    T = tts.TTS(dry=dry); common.TTS = T
    out = []
    nocr = False
    for f in ALLSC:
        if only and f.__name__ not in only: continue
        sc = f()
        if getattr(f, 'nocrystal', False) or sc.name >= '21d': nocr = True
        if nocr and 'SA' in sc.chars and ('SA', 'crystal') not in sc.tracks:
            sc.set('SA', 'crystal', False, at=0)
        out.append(sc)
    return out, T
if __name__ == '__main__':
    scs, T = build(dry='--dry' in sys.argv)
    tot = 0
    for s in scs:
        tot += s.duration
        print('%-22s %6.1f  %7.1f' % (s.name, s.duration, tot))
    print('TOTAL %.1f s = %.2f min' % (tot, tot / 60))
    if '--dry' in sys.argv:
        json.dump(T.requests, open('tts_requests.json', 'w'), ensure_ascii=False); print('new lines', len(T.requests))
