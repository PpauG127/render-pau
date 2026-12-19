"""Splits the edit into N parts of roughly equal frame counts (whole scenes) for parallel rendering."""
import json, os, sys
HERE = os.path.abspath(os.environ.get('EPDIR', '.'))
sc = json.load(open(f'{HERE}/build/scenes.json')); P = int(sys.argv[1]) if len(sys.argv) > 1 else 20
tot = sum(s['frames'] for s in sc); per = tot / P; parts, cur, acc = [], [], 0
for s in sc:
    cur.append(s['i']); acc += s['frames']
    if acc >= per * (len(parts) + 1) and len(parts) < P - 1: parts.append(cur); cur = []
if cur: parts.append(cur)
print('matrix=' + json.dumps({'include': [{'part': k, 'scenes': ' '.join(map(str, p))} for k, p in enumerate(parts)]}))
