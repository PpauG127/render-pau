# python lbuild.py <largo>: voces -> timing + vo.wav
import json,re,sys,os,hashlib,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,'/home/claude/tts'); from align import align
SR=24000; l=sys.argv[1]; L=json.load(open(f'longs/{l}.lines.json')); S=json.load(open('subvox.json')); TW=float(os.environ.get('WPS','3.25')); PAD=float(os.environ.get('PAD','.24'))
trim=lambda a:a[max(np.where(abs(a)>.01)[0][0]-200,0):np.where(abs(a)>.01)[0][-1]+1500]
def envf(a):
    n=int(len(a)/SR*30)+2; h=SR//30; e=np.array([np.sqrt((a[max(0,i*h-h//2):i*h+h]**2).mean()) if i*h<len(a) else 0 for i in range(n)]); e=e/(np.percentile(e,92)+1e-6); return [round(float(x),2) for x in np.convolve(np.clip((e-.12)*1.15,0,1),[.25,.5,.25],'same')]
def split(a,W,cs):
    # mete un respiro antes de cada palabra de cs (en el punto más silencioso)
    out=[];off=np.zeros(len(W));p0=0
    for c in cs:
        t=W[c][0]; i=int(t*SR); lo=max(p0+100,i-int(.30*SR)); hi=min(len(a)-1,i+int(.04*SR))
        if hi-lo<1500: continue
        x=np.convolve(np.abs(a[lo:hi]),np.ones(480)/480,'same'); j=lo+int(np.argmin(x)); out+= [a[p0:j],np.zeros(int(PAD*SR),'f4')]; p0=j; off[c:]+=PAD
    out.append(a[p0:]); return np.concatenate(out),[[w[0]+o,w[1]+o] for w,o in zip(W,off)]
t=.25; out=[]; pcm=[]; miss=[]
for i,x in enumerate(L):
    who=x.get('who') or ''; key=hashlib.md5((who+x['t']).encode()).hexdigest()[:12]; f=f'vox/{key}.flac'; words=[];cuts=[0];ev=[]
    if not os.path.exists(f): miss.append(x['t'][:50]); continue
    for w in x['t'].split():
        if w=='|': cuts.append(len(words))
        elif w=='^': ev.append(len(words))
        else: words.append(w)
    r=len(words)/(sf.info(f).frames/sf.info(f).samplerate); tp=1.0 if who else round(min(1.04,max(.86,TW/r)),2); c=f'vox/{key}_{tp:.2f}'
    if not os.path.exists(c+'.json'):
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'atempo={tp}','-ar',str(SR),'-ac','1',c+'.wav'],check=True); a,_=sf.read(c+'.wav',dtype='float32'); a=trim(a); tx=' '.join(words); W,h=align(a,SR,tx); assert len(W)==len(words); sf.write(c+'.wav',a,SR); json.dump([y[1:] for y in W],open(c+'.json','w'))
    a,_=sf.read(c+'.wav',dtype='float32'); W=json.load(open(c+'.json')); ab=abs(a); ac=a[ab>.02]; a=a*min(.105/(np.sqrt((ac**2).mean())+1e-6),.93/(ab.max()+1e-6))
    if not who:
        cs=sorted({c for c in cuts[1:]+ev if 0<c<len(words) and re.search(r'[.?!]$',words[c-1])}); a,W=split(a,W,cs)
    d=len(a)/SR; pcm.append((t,a)); out.append(dict(i=i,t=t,d=d,cuts=[t+(0 if c==0 else W[c][0]-.06) for c in cuts],ev=[(t+W[min(e,len(W)-1)][0] if e<len(W) else t+W[-1][1]-.25,e) for e in ev],cw=cuts,who=who or None,env=envf(a) if who else None,words=words,wt=[t+y[0] for y in W],end=t+d,mood=x.get('mood'))); t+=d+(x.get('gap') or .34)
if miss: print('FALTAN',len(miss),miss[:5]); sys.exit(1)
dur=t+1.2; b=np.zeros(int((dur+.3)*SR),'f4')
for s,a in pcm: j=int(s*SR); b[j:j+len(a)]+=a
sf.write(f'snd/{l}_vo.wav',b,SR); json.dump(dict(lines=out,dur=dur),open(f'longs/{l}.timing.json','w')); print(l,'min',round(dur/60,2))
