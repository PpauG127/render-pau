"""Find phrases in the filings' word boxes (pdftotext -bbox) → page number and box as fractions of the page."""
import re, html, json, sys, os
HERE = os.path.abspath(os.environ.get('EPDIR', '.'))
def load(key):
    t = open(f'{HERE}/review/pdf/{key}_words.html', encoding='utf-8', errors='ignore').read()
    pages = []
    for pm in re.finditer(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', t, re.S):
        W, H = float(pm.group(1)), float(pm.group(2)); ws = []
        for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pm.group(3)):
            ws.append((float(m[1]) / W, float(m[2]) / H, float(m[3]) / W, float(m[4]) / H, html.unescape(m[5])))
        pages.append(ws)
    return pages
norm = lambda s: re.sub(r'[^a-z0-9$]', '', s.lower())
def find(key, phrase, nth=1):
    toks = [norm(x) for x in phrase.split() if norm(x)]
    hits = []
    for p, ws in enumerate(load(key), 1):
        nw = [norm(w[4]) for w in ws]
        for i in range(len(nw)):
            if all(i + j < len(nw) and nw[i + j] == toks[j] for j in range(len(toks))):
                b = ws[i:i + len(toks)]
                hits.append((p, min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)))
    return hits
if __name__ == '__main__':
    for ph in sys.argv[2:]: print(ph, '->', [tuple(round(v, 3) if isinstance(v, float) else v for v in h) for h in find(sys.argv[1], ph)][:4])

def lines(key, page):
    ws = load(key)[page - 1]; rows = []
    for w in sorted(ws, key=lambda w: (round(w[1] * 400), w[0])):
        if rows and abs(rows[-1][0] - w[1]) < 0.004: rows[-1][1].append(w)
        else: rows.append([w[1], [w]])
    return [(round(r[0], 4), ' '.join(x[4] for x in sorted(r[1]))) for r in rows]
