# python pushvox.py <largo>: manda a GitHub las frases que aún no tienen voz
import json,sys,hashlib,os,subprocess
D=[x for l in sys.argv[1:] for x in json.load(open(f'longs/{l}.lines.json'))]; C=json.load(open('/home/claude/render-pau/liberty/vox/cast.json')); C.update(json.load(open('castvox.json'))); S=json.load(open('subvox.json'))
o=[{'who':x.get('who') or '','t':x['t']} for x in D]; o=[x for i,x in enumerate(o) if x not in o[:i]]; o=[x for x in o if not os.path.exists('vox/'+hashlib.md5((x['who']+x['t']).encode()).hexdigest()[:12]+'.flac')]
refs={f[:-5] for f in os.listdir('/home/claude/render-pau/liberty/vox/refs')}; print('sin ref',{x['who'] for x in o if x['who'] and C.get(x['who'],x['who']) not in refs})
d='/home/claude/render-pau/liberty/vox/'; json.dump(o,open(d+'lines.json','w'),indent=0,ensure_ascii=False); json.dump(C,open(d+'cast.json','w')); json.dump(S,open(d+'sub.json','w'),ensure_ascii=False); print(len(o),'frases',sum(len(x['t']) for x in o))
