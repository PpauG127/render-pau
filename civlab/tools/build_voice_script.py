"""Injects experiments/<slug>/narration.json into voice/generar_voces_*.py (LINES list)."""
import json, sys, os, re
d = sys.argv[1]; L = json.load(open(os.path.join(d, 'narration.json')))
lines = ",\n".join('[%d, "narrator", %s]' % (l['n'], json.dumps(l['text'], ensure_ascii=False)) for l in L)
for f in os.listdir(os.path.join(d, 'voice')):
    if f.endswith('.py'):
        p = os.path.join(d, 'voice', f); s = open(p, encoding='utf-8').read()
        s = re.sub(r'LINES = \[\n.*?\n\]', lambda m: 'LINES = [\n' + lines + '\n]', s, flags=re.S) if '#LINES#' not in s else s.replace('#LINES#', lines)
        open(p, 'w', encoding='utf-8').write(s); print('updated', p, len(L), 'lines')
