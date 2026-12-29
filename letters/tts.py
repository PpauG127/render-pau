import json,os,hashlib,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
V=dict(N=('af_heart',1.0,1),V=('af_bella',.98,1),J=('am_michael',.94,1),T=('bm_george',.98,1),M=('bf_isabella',.96,.97),G=('af_kore',.93,.93),C=('af_sky',1.0,1.02),R=('af_nova',1.02,1.03),P=('am_onyx',.95,1),K=('am_fenrir',1.0,.97),S=('am_santa',.88,1))
S=json.load(open('story.json'));k=None;D={}
SAY={'Harringtons':'Harringtons'}
for l in S['lines']:
    v,s,p=V[l['w']];t=l['t'].replace('...','... ').replace('Mm hm.','Mhm.').replace('fiance.','fiancé.')
    h=hashlib.md5(f'{t}{v}{s}{p}'.encode()).hexdigest()[:10];f=f'voice/{h}.wav'
    if not os.path.exists(f):
        k=k or Kokoro('/home/claude/short/voice/kokoro-v1.0.onnx','/home/claude/short/voice/voices-v1.0.bin')
        a,sr=k.create(t,voice=v,speed=s/p,lang='en-gb' if v[0]=='b' else 'en-us')
        if p!=1:
            u=int(round(1000*1/p));a=resample_poly(a,u,1000)
        e=np.where(np.abs(a)>.012)[0];a=a[max(0,e[0]-400):e[-1]+1400];a=a/np.abs(a).max()*.8;sf.write(f,a,24000)
    l['f']=h;D[l['id']]=dict(f=h,d=round(sf.info(f).duration,3))
json.dump(D,open('durs.json','w'));print(sum(x['d'] for x in D.values()))
