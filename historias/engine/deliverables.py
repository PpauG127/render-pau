"""Writes subtitles (SRT), the scene table (CSV), the clean script (MD) and the asset inventory (CSV)."""
import json, os, re, csv, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.abspath(os.environ.get('EPDIR', '.')))
from render import FPS, ROOT
OUT = f'{ROOT}/out/deliver'; os.makedirs(OUT, exist_ok=True)
_EPN = os.path.basename(ROOT).upper()
sc = json.load(open(f'{ROOT}/build/scenes.json'))

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'

def display(vo):
    vo = vo.replace('I ninety-five', 'I-95')
    return vo

def chunks(text, maxc=84):
    words = text.split(); out, cur = [], ''
    for w in words:
        if len(cur) + len(w) + 1 > maxc and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
        if re.search(r'[.?!]$', cur) and len(cur) > maxc * .45: out.append(cur); cur = ''
    if cur: out.append(cur)
    return out

def two_lines(s, n=42):
    if len(s) <= n: return s
    mid = len(s) // 2; i = s.rfind(' ', 0, mid + 8)
    return s[:i] + '\n' + s[i + 1:]

srt, k = [], 1
for s in sc:
    t0 = s['vo_start']
    if s['vo']:
        parts = chunks(display(s['vo'])); total = sum(len(p) for p in parts); t = t0
        for p in parts:
            d = s['vo_dur'] * len(p) / total
            srt.append(f'{k}\n{ts(t)} --> {ts(t + d - 0.04)}\n{two_lines(p)}\n'); k += 1; t += d
    elif s['v']['t'] == 'msg':
        st = s['start_f'] / FPS; en = (s['start_f'] + s['frames']) / FPS
        lines = '\n'.join(f'{w}: {b}' for w, b, _ in s['v']['bubbles'])
        srt.append(f'{k}\n{ts(st + .25)} --> {ts(en - .1)}\n[Text message]\n{lines}\n'); k += 1
open(f'{OUT}/{_EPN}_subtitles_en-US.srt', 'w').write('\n'.join(srt))

# scene table
def onscreen(v):
    keys = ['over', 'sub', 'kicker', 'big', 'value', 'label', 'title', 'date', 'text', 'headline', 'note']
    out = [str(v[k]).replace('\n', ' ') for k in keys if v.get(k)]
    if v['t'] == 'msg': out += [f'{w}: "{b}"' for w, b, _ in v['bubbles']]
    if v['t'] in ('ledger',): out += [f'{a} = {b}' for a, b, _ in v['rows']]
    if v['t'] in ('tl',): out += [f'{a} {b}' for a, b in v['items']]
    if v['t'] in ('vs',): out += [v['left'][0] + ': ' + ' / '.join(v['left'][1]), v['right'][0] + ': ' + ' / '.join(v['right'][1])]
    if v['t'] == 'doc': out += v['lines']
    return ' | '.join(out)
MOVE = dict(photo=lambda v: {'in': 'push-in 100→106 % (smoothstep)', 'out': 'pull-out 106→100 %', 'pl': 'pan left at 106 %', 'pr': 'pan right at 106 %'}.get(v['mv'], 'still'),
            msg=lambda v: 'bubbles: opacity 0→100 %, +24 px rise, 7 frames; reading gap ≤2.2 s', doc=lambda v: 'highlight sweep L→R 12 frames, then hold',
            dots=lambda v: 'dots revealed in 3-row groups, single layer')
with open(f'{OUT}/{_EPN}_scene_table.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['#', 'block', 'start', 'end', 'frames', 'narration', 'visual type', 'asset', 'on-screen text', 'source tag', 'motion', 'music cue', 'transition'])
    for s in sc:
        v = s['v']; st = s['start_f'] / FPS; en = (s['start_f'] + s['frames']) / FPS
        w.writerow([s['i'], s['block'], ts(st), ts(en), s['frames'], display(s['vo']) or '(silence)', v['t'], v.get('img', 'vector graphic'),
                    onscreen(v), v.get('tag') or v.get('src') or '', MOVE.get(v['t'], lambda v: 'fade/rise 8 frames, then hold')(v), s['m'] or '', 'cut'])

# clean script
BN = {0: 'Cold open', 1: 'Fifteen minutes between the photo and the story', 2: 'How it went viral', 3: 'Past the goal',
      4: 'Johnny has to ask', 5: 'The lawsuit and the balance', 6: 'Follow the money', 7: 'The full conversation',
      8: 'What Johnny knew', 9: 'Who answered, who got refunded', 10: 'Paying it forward'}
import content as _c
BN = getattr(_c, 'BLOCKS', BN)
md = [f"# {getattr(_c, 'TITLE', 'Episode')}", '', 'Narration script (US English) · timings from the final edit (planned pace until the voice exists)', '']
cur = None
for s in sc:
    if s['block'] != cur:
        cur = s['block']; md += ['', f'## {BN[cur]}  ·  {ts(s["start_f"] / FPS)[:8]}', '']
    if s['vo']: md.append(display(s['vo']))
    elif s['v']['t'] == 'msg': md.append('*[Silence — on screen: ' + ' / '.join(f'{a}: "{b}"' for a, b, _ in s['v']['bubbles']) + ']*')
md += ['', f'Words: {sum(len(s["vo"].split()) for s in sc)}']
open(f'{OUT}/{_EPN}_script.md', 'w').write('\n'.join(md))
print('srt cues', k - 1)
