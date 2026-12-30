# curvas de boca exactas a partir de los tiempos de fonema del modelo de voz
import json,base64,numpy as np,soundfile as sf,os,re
from scipy.ndimage import gaussian_filter1d as gf
src=open('tts.py').read();exec(src[src.index('V=dict'):src.index('S=json')])
S=json.load(open('story.json'));P='/home/claude/short/voice/';C='voice/ph.json';PH=json.load(open(C)) if os.path.exists(C) else {};k=None;ch=0
for l in S['lines']:
    v,s,p=V[l['w']];t=l['t'].replace('...','... ').replace('Mm hm.','Mhm.').replace('fiance.','fiancé.')
    import hashlib;h=hashlib.md5(f'{t}{v}{s}{p}'.encode()).hexdigest()[:10]
    if h in PH:continue
    if k is None:
        from kokoro_onnx import Kokoro
        k=Kokoro(P+'kokoro-t.onnx',P+'voices-v1.0.bin')
    a,sr,T=k.create_timed(t,voice=v,speed=s/p,lang='en-gb' if v[0]=='b' else 'en-us')
    if p!=1:
        from scipy.signal import resample_poly
        a=resample_poly(a,int(round(1000/p)),1000)
    e=np.where(np.abs(a)>.012)[0];o=max(0,e[0]-400)/24000;n=min(len(a),e[-1]+1400)-max(0,e[0]-400);d=sf.info(f'voice/{h}.wav').frames
    if abs(n-d)>240:q=a[max(0,e[0]-400):e[-1]+1400];sf.write(f'voice/{h}.wav',q/np.abs(q).max()*.8,24000);ch=ch+1
    PH[h]=[[x.phoneme,round(x.start/p-o,3),round(x.end/p-o,3)] for x in T]
    if len(PH)%20==0:json.dump(PH,open(C,'w'),ensure_ascii=False)
json.dump(PH,open(C,'w'),ensure_ascii=False);print('voces cambiadas',ch)
#        jaw wide pucker press fv
VT={'ᵻ':(.26,.35,0),'ɑ':(.92,.05,0),'a':(.85,.15,0),'æ':(.78,.5,0),'ʌ':(.55,.1,0),'ə':(.36,.1,0),'ɐ':(.5,.1,0),'ɚ':(.32,0,.32),'ɜ':(.38,0,.35),'ɛ':(.55,.4,0),'e':(.45,.5,0),'ɪ':(.28,.5,0),'i':(.22,.8,0),'o':(.5,0,.7),'ɔ':(.68,0,.45),'ɒ':(.75,0,.3),'u':(.22,0,.9),'ʊ':(.28,0,.65),'w':(.14,0,1),'ɹ':(.2,0,.5),'ɾ':(.2,.15,0),'l':(.32,.15,0),'θ':(.2,.1,0),'ð':(.2,.1,0),'s':(.10,.35,0),'z':(.10,.35,0),'t':(.13,.2,0),'d':(.15,.2,0),'n':(.16,.15,0),'ʃ':(.13,0,.6),'ʒ':(.13,0,.6),'ʧ':(.13,0,.55),'ʤ':(.13,0,.55),'k':(.24,.1,0),'ɡ':(.24,.1,0),'g':(.24,.1,0),'ŋ':(.2,.1,0),'h':(.3,.05,0),'j':(.17,.6,0),'ʔ':(.2,0,0),'A':(.5,.45,0),'I':(.75,.3,0),'O':(.5,0,.65),'Q':(.5,0,.6),'W':(.75,.0,.35),'Y':(.6,0,.45),'ᵊ':(.25,0,0),'x':(.2,0,0)}
F=60;OUT={};unk={}
for h,Q in PH.items():
    wav,sr=sf.read(f'voice/{h}.wav');n=int(len(wav)/sr*F)+14;A=np.zeros((n,5));st=0;last=None
    lo=np.array([np.sqrt(np.mean(wav[max(0,int((i/F-.03)*sr)):int((i/F+.03)*sr)]**2)+1e-9) if i/F<len(wav)/sr else 0 for i in range(n)]);lo=np.clip(lo/np.percentile(lo,85),0,1.25)
    for c,a,b in Q:
        if c in 'ˈˌ':st=.22 if c=='ˈ' else .08;tgt=None
        elif c=='ː':tgt=last
        elif c in 'mbp':tgt=(0,.05,0,1,0)
        elif c in 'fv':tgt=(.08,.05,0,0,1)
        elif c in VT:
            j,w,u=VT[c];big=j>.4;tgt=(min(1,j*(1+(st if big else 0))),w,u,0,0)
            if big:st=0
        else:
            tgt=(0,0,0,0,0)
            if c.strip() and c not in '.,!?;:—…"“”’\'-()':unk[c]=unk.get(c,0)+1
        if tgt is None:tgt=last or (0,0,0,0,0)
        if c==' ' and b-a<.09 and last:tgt=tuple(.6*x for x in last[:3])+(0,0)
        ld=.045;i0,i1=int(max(0,(a-ld)*F)),max(int((a-ld)*F)+1,int(np.ceil((b-ld)*F)));A[i0:i1]=tgt;last=tgt
    press=np.minimum(1,gf(A[:,3],1.3)*1.7);fv=np.minimum(1,gf(A[:,4],1.5)*1.5);jaw=gf(A[:,0],2.0)*(.55+.45*gf(lo,3));wd=gf(A[:,1],3.0);pk=gf(A[:,2],3.2)
    jaw=jaw*(1-.95*press)*(1-.7*fv);B=np.c_[jaw,wd,pk,press,fv];B[-4:]*=np.array([.75,.5,.25,0])[:,None]
    OUT[h]=base64.b64encode((np.clip(B,0,1)*255).astype(np.uint8).tobytes()).decode()
json.dump(OUT,open('vis.json','w'));print(len(OUT),'lineas',os.path.getsize('vis.json')//1000,'KB','sin tabla',unk)
