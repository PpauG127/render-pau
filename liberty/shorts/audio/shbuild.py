# python shbuild.py nombre...  voces (vox/) -> shorts/<v>.timing.json + snd/<v>_vo.wav
import json,re,sys,os,hashlib,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/tts'); from align import align
SR=24000; TEMPO=float(os.environ.get('TEMPO','1.1')); ALL=json.load(open('lines_all.json'))
trim=lambda a:a[max(np.where(abs(a)>.01)[0][0]-200,0):np.where(abs(a)>.01)[0][-1]+1500]
def envf(a):
    n=int(len(a)/SR*30)+2; h=SR//30; e=np.array([np.sqrt((a[max(0,i*h-h//2):i*h+h]**2).mean()) if i*h<len(a) else 0 for i in range(n)]); e=e/(np.percentile(e,92)+1e-6); return [round(float(x),2) for x in np.convolve(np.clip((e-.12)*1.15,0,1),[.25,.5,.25],'same')]
def gaps(v):
    s=open(f'shorts/{v}.js').read(); return s
for v in sys.argv[1:]:
    src=gaps(v); L=[l for l in ALL if l['v']==v]; t=.06; out=[]; pcm=[]
    for i,l in enumerate(L):
        who=l['who']; key=hashlib.md5((who+l['t']).encode()).hexdigest()[:12]; f=f'vox/{key}.flac'; words=[];cuts=[0];ev=[]
        for w in l['t'].split():
            if w=='|': cuts.append(len(words))
            elif w=='^': ev.append(len(words))
            else: words.append(w)
        i0=sf.info(f); tp=1.0 if who else round(min(1.06,max(.84,3.85/(len(words)/(i0.frames/i0.samplerate)))),2); c=f'vox/{key}_{tp:.2f}'
        if not os.path.exists(c+'.json'):
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'atempo={tp}','-ar',str(SR),'-ac','1',c+'.wav'],check=True); a,_=sf.read(c+'.wav',dtype='float32'); a=trim(a); W,h=align(a,SR,' '.join(words)); assert len(W)==len(words); sf.write(c+'.wav',a,SR); json.dump([x[1:] for x in W],open(c+'.json','w'))
        a,_=sf.read(c+'.wav',dtype='float32'); W=json.load(open(c+'.json')); ab=abs(a); ac=a[ab>.02]; a=a*min(.105/(np.sqrt((ac**2).mean())+1e-6),.93/(ab.max()+1e-6)); d=len(a)/SR
        q=src.find(l['t'].replace("'","\\'")[:40]); q=src.find(l['t'][:40]) if q<0 else q; e=src.find('\nL(',q); blk=src[q:e if e>0 else None]; g=re.search(r'gap: ([\d.]+)',blk); gap=float(g.group(1)) if g else .13
        pcm.append((t,a)); out.append(dict(i=i,t=t,d=d,cuts=[t+(0 if c==0 else W[c][0]-.05) for c in cuts],ev=[(t+W[min(e,len(W)-1)][0] if e<len(W) else t+W[-1][1]-.25,e) for e in ev],cw=cuts,who=who or None,env=envf(a) if who else None,words=words,wt=[t+x[0] for x in W],end=t+d)); t+=d+gap
    dur=t+.45; b=np.zeros(int((dur+.3)*SR),'f4')
    for s,a in pcm: j=int(s*SR); b[j:j+len(a)]+=a
    sf.write(f'snd/{v}_vo.wav',b,SR); json.dump(dict(lines=out,dur=dur),open(f'shorts/{v}.timing.json','w')); print(v,round(dur,1),'planos cortos',[round(b-a,1) for o in out for a,b in zip(o['cuts'],o['cuts'][1:]+[o['end']]) if b-a<1.2])
