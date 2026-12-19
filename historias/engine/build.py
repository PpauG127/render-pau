"""Builds the edit decision list (build/scenes.json) from script.py and the measured narration.
Each scene = one narration line (real audio length, or planned length at WPM until the voice exists) + its pause. Total is fitted to exactly 36,000 frames
by adjusting pauses only at block boundaries and silent message holds (never by speeding up the voice)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(os.environ.get('EPDIR', '.')))
from content import S
ROOT = os.path.abspath(os.environ.get('EPDIR', '.')); FPS = 24; TOTAL_F = 36000
WPM = 167   # planned narration pace (no voice yet); when the real voice arrives, its measured lengths replace these
LEAD = 0.25   # silence before the first word

man = json.load(open(f'{ROOT}/audio/vo_manifest.json')) if os.path.exists(f'{ROOT}/audio/vo_manifest.json') else {}
durs = []
for i, s in enumerate(S):
    m = man.get(str(i))
    durs.append(m['dur'] if m else len(s['vo'].split()) / (WPM / 60))
pauses = [s['p'] for s in S]

def total(): return LEAD + sum(durs) + sum(pauses)
slack = TOTAL_F / FPS - total()
# where we may add/remove air: last line of each block, silent message holds, lines followed by >=1s pauses
adj = [i for i, s in enumerate(S) if (i + 1 == len(S) or S[i + 1]['block'] != s['block']) or not s['vo'] or s['p'] >= 1.0]
print(f'narration {sum(durs):.1f}s  pauses {sum(pauses):.1f}s  total {total():.1f}s  slack {slack:+.1f}s over {len(adj)} slots')
if slack > 0 and slack / len(adj) > 4.0:
    # a long gap would sit only at block ends: give every line a little air instead, block ends a bit more
    w = [2.0 if i in adj else 1.0 for i in range(len(S))]
    for i in range(len(S)): pauses[i] += slack * w[i] / sum(w)
elif slack > 0:
    per = slack / len(adj)
    for i in adj: pauses[i] += per
else:
    for i in adj: pauses[i] = max(0.3, pauses[i] + slack / len(adj))
scenes, t = [], 0.0
bounds = [0]
acc = LEAD
for i, s in enumerate(S):
    acc += durs[i] + pauses[i]
    bounds.append(round(acc * FPS))
bounds[-1] = TOTAL_F
for i, s in enumerate(S):
    f0, f1 = bounds[i], bounds[i + 1]
    vo_start = (LEAD if i == 0 else 0) + f0 / FPS if i else LEAD
    scenes.append(dict(i=i, block=s['block'], start_f=f0, frames=f1 - f0, vo=s['vo'], v=s['v'], m=s['m'],
                       vo_file=(man.get(str(i)) or {}).get('file'), vo_dur=durs[i],
                       vo_start=(f0 / FPS + (LEAD if i == 0 else 0.0)), pause=pauses[i]))
scenes[-1]['final_fade'] = 0
import common as _ct
_used = _ct.rotate(scenes)
print('distinct photos', len(_used), 'photo slots', sum(_used.values()))
os.makedirs(f'{ROOT}/build', exist_ok=True)
json.dump(scenes, open(f'{ROOT}/build/scenes.json', 'w'), indent=1)
print('scenes', len(scenes), 'frames', sum(s['frames'] for s in scenes), 'min/max scene s',
      min(s['frames'] for s in scenes) / FPS, max(s['frames'] for s in scenes) / FPS)
