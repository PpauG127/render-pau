import json,re,sys,numpy as np,soundfile as sf,os,time
sys.path.insert(0,'/home/claude/tts')
from kokoro_onnx import Kokoro; from align import align
os.chdir('/home/claude/tts'); k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin'); SR=24000
L=json.load(open('/home/claude/film/lines.json')); SUB={"Laboulaye":"Laboolay","Viollet-le-Duc":"Vee-oh-lay-luh-Dook","Isère":"Eezair","Khedive":"Kedeev","Gaget":"Gazhay","Gauthier":"Goat-yay","Édouard":"Ed-wahr","Eugène":"Uh-zhen","Frédéric":"Frederic","Auguste":"Oh-goost","Longo":"Longo","Bozérian":"Boz-airian"}
def tts(t):
    for a,b in SUB.items(): t=re.sub(a,b,t)
    return t
trim=lambda a:a[max(np.where(abs(a)>.01)[0][0]-300,0):np.where(abs(a)>.01)[0][-1]+1800]
import hashlib; CB=os.path.isdir('/home/claude/film/cb') and not os.environ.get('KOKORO'); TEMPO=float(os.environ.get('TEMPO','1.0')); CBV=f'{TEMPO:.2f}'
os.makedirs('ln',exist_ok=True); t=.25; out=[]; pcm=[]; T0=time.time()
def envf(a):
    n=int(len(a)/SR*30)+2; h=SR//30; e=np.array([np.sqrt((a[max(0,i*h-h//2):i*h+h]**2).mean()) if i*h<len(a) else 0 for i in range(n)]); e=e/(np.percentile(e,92)+1e-6); e=np.clip((e-.12)*1.15,0,1); return [round(float(x),2) for x in np.convolve(e,[.25,.5,.25],'same')]
PAR=int(sys.argv[1]) if len(sys.argv)>1 else None
for i,l in enumerate(L):
    if PAR is not None and i%2!=PAR: continue
    if 'sec' in l: out.append(dict(sec=l['sec'],t=t)); t+=.35 if i else 0; continue
    toks=l['t'].split(); words=[];cuts=[0];ev=[]
    for w in toks:
        if w=='|': cuts.append(len(words))
        elif w=='^': ev.append(len(words))
        else: words.append(w)
    txt=' '.join(words); v=l.get('voice') or 'am_puck'; sp=l.get('sp') or 1.1; fn=f"ln/{abs(hash((txt,v,sp)))%10**12}.npy"
    import hashlib; fn='ln/'+hashlib.md5((tts(txt)+v+str(sp)).encode()).hexdigest()
    who=l.get('who'); st=txt.startswith('GOOD MORNING, NEW YORK'); dk=hashlib.md5((('statue' if st else who or '')+(l['t'] if who else txt)).encode()).hexdigest()[:12]; cb=('/home/claude/film/cbd/' if who or st else '/home/claude/film/cbt/')+dk+'.flac'
    if CB and (who or st or not l.get('voice')) and os.path.exists(cb):
        tp=1.0 if who or st else TEMPO; fn=f'ln/x{tp:.2f}_{who or ""}_'+hashlib.md5(txt.encode()).hexdigest()[:10]+('_'+str(os.path.getsize(cb)))
        if not os.path.exists(fn+'.wav'):
            import subprocess; af=f'atempo={tp}'+(',aecho=0.8:0.7:90|190|320:0.45|0.3|0.18,bass=g=5' if st else ''); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',cb,'-af',af,'-ar',str(SR),'-ac','1','/tmp/cb%s.wav'%(PAR,)],check=True); a,_=sf.read('/tmp/cb%s.wav'%(PAR,),dtype='float32'); a=trim(a); W,h=align(a,SR,tts(txt)); W=[x[1:] for x in W]; assert len(W)==len(words); sf.write(fn+'.wav',a,SR); json.dump(W,open(fn+'.json','w'))
    elif who: print('SIN VOZ',who,txt); v='am_puck'; fn='ln/'+hashlib.md5((who+txt).encode()).hexdigest()
    if os.path.exists(fn+'.wav'): a,_=sf.read(fn+'.wav',dtype='float32'); W=json.load(open(fn+'.json'))
    else:
        a,_=k.create(tts(txt),voice=v,speed=sp,lang='en-us',sentence_pause=.3,clause_pause=.1); a=trim(a); W,h=align(a,SR,tts(txt)); assert len(W)==len(words),(len(W),len(words),txt); sf.write(fn+'.wav',a,SR); json.dump([x[1:] for x in W],open(fn+'.json','w')); W=[x[1:] for x in W]
    ab=abs(a); ac=a[ab>.02] if (ab>.02).sum()>2000 else a; a=a*min(.105/(np.sqrt((ac**2).mean())+1e-6),.93/(ab.max()+1e-6)); a=a*(l.get('vol') or 1); d=len(a)/SR; pcm.append((t,a)); gap=l.get('gap') or .42
    out.append(dict(i=i,t=t,d=d,cuts=[t+(0 if c==0 else W[c][0]-.06) for c in cuts],ev=[(t+W[min(e,len(W)-1)][0] if e<len(W) else t+W[-1][1]-.25,e) for e in ev],cw=cuts,who=l.get('who'),env=envf(a) if l.get('who') else None,words=words,wt=[t+x[0] for x in W],end=t+d+gap)); t+=d+gap
    if i%10==0: print(i,round(t,1),round(time.time()-T0),flush=True)
if PAR is not None: sys.exit()
b=np.zeros(int((t+.5)*SR),'f4')
for s,a in pcm: j=int(s*SR); b[j:j+len(a)]+=a
sf.write('/home/claude/film/vo.wav',b,SR); json.dump(dict(lines=out,dur=t),open('/home/claude/film/timing.json','w')); print('TOTAL',t/60)
