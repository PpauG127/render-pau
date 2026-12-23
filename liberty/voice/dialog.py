# Voces de los personajes: python dialog.py <parte> <partes>
import json,re,sys,os,hashlib,random,subprocess,urllib.request,numpy as np,torch,soundfile as sf
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
P,N=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('out',exist_ok=True); os.makedirs('pv',exist_ok=True); torch.set_num_threads(os.cpu_count())
B='https://huggingface.co/rhasspy/piper-voices/resolve/main/'
PV=dict(tom=('fr/fr_FR/tom/medium/fr_FR-tom-medium',None),pierre=('fr/fr_FR/upmc/medium/fr_FR-upmc-medium',1),siwis=('fr/fr_FR/siwis/medium/fr_FR-siwis-medium',None),thorsten=('de/de_DE/thorsten/medium/de_DE-thorsten-medium',None),imre=('hu/hu_HU/imre/medium/hu_HU-imre-medium',None))
TX=dict(fr="Mais enfin, regardez-moi ça ! C'est absolument magnifique, je vous assure. On va construire quelque chose de très grand, et tout le monde en parlera pendant des siècles.",de="Also, das ist doch wirklich unglaublich! Ich habe so etwas noch nie gesehen. Kommen Sie bitte näher, und schauen Sie sich das ganz genau an.",hu="Hát ez egészen hihetetlen! Ilyet még soha életemben nem láttam. Jöjjenek közelebb, és nézzék meg nagyon alaposan, mert ez fontos!")
CAST=dict(bart=('tom',0),labo=('pierre',-1),eiff=('pierre',.5),viol=('tom',-3),parisi=('tom',1.5),eng1=('pierre',1.5),moth=('siwis',-2.5),prus=('thorsten',0),pulz=('imre',0),im1=('imre',-1.5))
def ref(w):
    f=f'refs/{w}.flac'
    if os.path.exists(f): return f
    v,p=CAST[w]; path,sp=PV[v]; m=f'pv/{v}.onnx'
    if not os.path.exists(m):
        for e in ('','.json'): urllib.request.urlretrieve(B+path+'.onnx'+e,m+e)
    subprocess.run([sys.executable,'-m','piper','-m',m,'-f',f'pv/{w}.wav']+(['-s',str(sp)] if sp is not None else []),input=TX[path[:2]].encode(),check=True)
    r=2**(p/12); sr=sf.info(f'pv/{w}.wav').samplerate; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'pv/{w}.wav','-af',f'asetrate={int(sr*r)},aresample=24000,atempo={1/r:.4f}','-ac','1',f'pv/{w}_r.wav'],check=True); return f'pv/{w}_r.wav'
D=json.load(open('dialog.json')); mine=[(i,d) for i,d in enumerate(sorted(D,key=lambda d:d['who'])) if i*N//len(D)==P]
M=ChatterboxTTS.from_pretrained(device='cpu'); W=WhisperModel('small.en',device='cpu',compute_type='int8')
norm=lambda s:re.sub(r"[^a-z ]","",s.lower().replace('-',' ')).split()
def wer(a,b):
    d=list(range(len(b)+1))
    for x in a:
        p=d[:]; d[0]=p[0]+1
        for j,y in enumerate(b): d[j+1]=min(p[j+1]+1,d[j]+1,p[j]+(x!=y))
    return d[-1]/max(1,len(a))
def trim(a): k=np.where(np.abs(a)>.012)[0]; return a[max(k[0]-300,0):k[-1]+1600] if len(k) else a
rep=[]
for i,d in mine:
    w=d['who']; t=d['t']; f=ref(w); st=w=='statue'; tt=t.capitalize().replace('new york','New York') if t.isupper() else t; tt=tt.replace('Édouard','Edward'); best=None
    for k in range(6):
        torch.manual_seed(31*i+k*7+1); random.seed(k); a=trim(M.generate(tt,audio_prompt_path=f,exaggeration=.95 if st else .72,cfg_weight=.45,temperature=.8)[0].numpy()); h=' '.join(s.text for s in W.transcribe(torch.nn.functional.interpolate(torch.tensor(a)[None,None],scale_factor=16000/M.sr,mode='linear')[0,0].numpy(),language='en')[0]); e=wer(norm(tt),norm(h)); r=len(norm(tt))/(len(a)/M.sr); bad=e+(.4 if r<.8 or r>5.5 else 0)
        if best is None or bad<best[0]-.02: best=(bad,a,h)
        if k>=1 and best[0]<.10: break
    a=best[1]; a=a/max(1e-4,np.sqrt((a[np.abs(a)>.01]**2).mean()))*.09; n=hashlib.md5((w+t).encode()).hexdigest()[:12]; sf.write(f'out/{n}.flac',np.clip(a,-1,1),M.sr); rep.append([w,t,round(best[0],2),best[2]]); print(rep[-1],flush=True)
json.dump(rep,open(f'out/drep{P:02d}.json','w'))
