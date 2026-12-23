# Narracion provisional: python gen.py <parte> <partes>  -> out/NNN.flac
import json,re,sys,os,random,numpy as np,torch,soundfile as sf
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
P,N=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('out',exist_ok=True); torch.set_num_threads(os.cpu_count())
SUB={"Laboulaye":"Laboolay","Viollet-le-Duc":"Veeo-lay luh Duke","Isère":"Ee-zair","Khedive":"Kedeev","Édouard":"Edward","Eugène":"Eugene","Frédéric":"Frederic","Auguste":"Ogoost","Bedloe's":"Bedlow's"}
L=[(i,l) for i,l in enumerate(json.load(open('lines.json'))) if 't' in l and not l.get('voice')]
tot=sum(len(l['t']) for _,l in L); acc=0; mine=[]
for i,l in L:
    if int(acc/tot*N)==P: mine.append((i,l))
    acc+=len(l['t'])
M=ChatterboxTTS.from_pretrained(device='cpu'); W=WhisperModel('base.en',device='cpu',compute_type='int8')
norm=lambda s:re.sub(r"[^a-z ]","",s.lower().replace('-',' ')).split()
def wer(a,b):
    d=list(range(len(b)+1))
    for x in a:
        p=d[:]; d[0]=p[0]+1
        for j,y in enumerate(b): d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]/max(1,len(a))
def trim(a):
    k=np.where(np.abs(a)>.012)[0]; return a[max(k[0]-300,0):k[-1]+1500] if len(k) else a
rep={}
for i,l in mine:
    t=re.sub(r'\s+',' ',re.sub(r'[|^]','',l['t'])).strip().replace('...','…')
    for a,b in SUB.items(): t=t.replace(a,b)
    ch=[]
    for s in re.split(r'(?<=[.?!…])\s+',t):
        if ch and (len(ch[-1])+len(s)<210): ch[-1]+=' '+s
        else: ch.append(s)
    if len(ch)>1 and len(ch[-1])<28: x=ch.pop(); ch[-1]+=' '+x
    out=[]
    for c in ch:
        best=None
        for k in range(5):
            torch.manual_seed(1000*i+17*k+7); random.seed(k)
            w=trim(M.generate(c.replace('…','...'),exaggeration=.6,cfg_weight=.4,temperature=.75)[0].numpy()); d=len(w)/M.sr
            h=' '.join(s.text for s in W.transcribe(torch.nn.functional.interpolate(torch.tensor(w)[None,None],scale_factor=16000/M.sr,mode='linear')[0,0].numpy(),language='en')[0])
            e=wer(norm(c),norm(h)); rate=len(norm(c))/d; bad=e+(.3 if rate<1.7 or rate>4.6 else 0)
            if best is None or bad<best[0]-.02: best=(bad,w,h,rate)
            if k>=1 and best[0]<.12: break
        print(i,round(best[0],2),round(best[3],2),c[:60],flush=True); rep.setdefault(i,[]).append([round(best[0],3),round(best[3],2),c,best[2]])
        w=best[1]; w=w/max(1e-4,np.sqrt((w[np.abs(w)>.01]**2).mean()))*.09; out+= [w,np.zeros(int(M.sr*.16),'f4')]
    sf.write(f'out/{i:03d}.flac',np.clip(np.concatenate(out[:-1]),-1,1),M.sr)
json.dump(rep,open(f'out/rep{P:02d}.json','w'))
