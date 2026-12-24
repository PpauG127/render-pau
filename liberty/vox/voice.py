# Voces provisionales: python voice.py <parte> <partes>. lines.json = [{who,t}], who vacío = narrador. Salida out/md5(who+t)[:12].flac
import json,re,sys,os,hashlib,random,numpy as np,torch,soundfile as sf
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
P,N=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('out',exist_ok=True); torch.set_num_threads(os.cpu_count())
CAST=json.load(open('cast.json')); SUB=json.load(open('sub.json')); L=json.load(open('lines.json')); tot=sum(len(l['t'])+25 for l in L); acc=0; mine=[]
for i,l in enumerate(L):
    if int(acc/tot*N)==P: mine.append((i,l))
    acc+=len(l['t'])+25
M=ChatterboxTTS.from_pretrained(device='cpu'); W=WhisperModel('small.en',device='cpu',compute_type='int8')
norm=lambda s:re.sub(r"[^a-z ]","",s.lower().replace('-',' ')).split()
def wer(a,b):
    d=list(range(len(b)+1))
    for x in a:
        p=d[:]; d[0]=p[0]+1
        for j,y in enumerate(b): d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]/max(1,len(a))
def trim(a): k=np.where(np.abs(a)>.012)[0]; return a[max(k[0]-300,0):k[-1]+1500] if len(k) else a
rep=[]
for i,l in mine:
    who=l.get('who') or ''; key=hashlib.md5((who+l['t']).encode()).hexdigest()[:12]
    t=re.sub(r'\s+',' ',re.sub(r'[|^]','',l['t'])).strip()
    for a,b in SUB.items(): t=t.replace(a,b)
    ch=[]
    for s in re.split(r'(?<=[.?!])\s+',t):
        if ch and len(ch[-1])+len(s)<(210 if not who else 160): ch[-1]+=' '+s
        else: ch.append(s)
    if len(ch)>1 and len(ch[-1])<28: x=ch.pop(); ch[-1]+=' '+x
    ref=f"refs/{CAST.get(who,who)}.flac" if who else None
    if ref and not os.path.exists(ref): print('::warning::sin referencia',who); ref=None
    kw=dict(exaggeration=.72,cfg_weight=.45,temperature=.8) if who else dict(exaggeration=.6,cfg_weight=.4,temperature=.75)
    if ref: kw['audio_prompt_path']=ref
    out=[]
    for c in ch:
        best=None
        for k in range(6):
            torch.manual_seed(1000*i+17*k+7); random.seed(k); w=trim(M.generate(c,**kw)[0].numpy()); d=len(w)/M.sr
            h=' '.join(s.text for s in W.transcribe(torch.nn.functional.interpolate(torch.tensor(w)[None,None],scale_factor=16000/M.sr,mode='linear')[0,0].numpy(),language='en')[0]); e=wer(norm(c),norm(h)); r=len(norm(c))/d
            bad=e+(.35 if (r<(.8 if who else 1.7) or r>(5.5 if who else 4.6)) else 0)
            if best is None or bad<best[0]-.02: best=(bad,w,h,r)
            if best[0]<(.10 if k else .03): break
        print(i,who,round(best[0],2),round(best[3],2),c[:70],flush=True); rep.append([key,who,round(best[0],3),round(best[3],2),c,best[2]])
        w=best[1]; out+=[w/max(1e-4,np.sqrt((w[np.abs(w)>.01]**2).mean()))*.09,np.zeros(int(M.sr*(.16 if not who else .22)),'f4')]
    sf.write(f'out/{key}.flac',np.clip(np.concatenate(out[:-1]),-1,1),M.sr)
json.dump(rep,open(f'out/rep{P:02d}.json','w'))
