"""Tiempos, voces y labios de la prueba «Los gigantes» (24 fps)."""
import json,os,re,numpy as np
from scipy.io import wavfile
B=os.path.dirname(os.path.abspath(__file__))+"/";FPS=24
VZ=json.load(open(B+"voz/voz.json"));G={g["id"]:g for g in json.load(open(B+"voz/g.json"))}
INI={"L001":.95,"L002":4.15,"L003":6.65,"L004":8.25,"L005":9.72,"L006":12.05,"L007":14.62,"L008":16.08,"L009":19.45,"L010":21.45,"L011":23.35,"L012":26.1}
PL=[(0,31,"A"),(31,98,"A"),(98,234,"A"),(234,281,"A"),(281,350,"B"),(350,384,"B"),(384,432,"B"),(432,504,"A"),(504,557,"B"),(557,625,"B"),(625,642,"B"),(642,664,"B"),(664,720,"A")]
VOC=dict(a=(1.,1.06,0),e=(.62,1.12,0),i=(.42,1.18,0),o=(.78,.82,.75),u=(.45,.72,1.));_C={}
def linea(i):
    if i in _C:return _C[i]
    if os.path.exists(B+'voz/env.json'):
        E=json.load(open(B+'voz/env.json'))[i];e=np.array(E)
    else:
        sr,x=wavfile.read(B+f"voz/{i}.wav");x=x.astype(float);x=x if x.ndim==1 else x.mean(1);w=int(sr*.03);e=np.sqrt(np.convolve(x**2,np.ones(w)/w,"same"))[::sr//200];e=np.clip(e/np.percentile(e,95),0,1.15)
    d,a,b=VZ[i];V=[]
    for p,s,f in zip(G[i]["texto"].split(),a,b):
        q=[c for c in p.lower().translate(str.maketrans("áéíóúü","aeiouu")) if c in "aeiou"] or ["a"]
        for k,c in enumerate(q):V.append((s+(f-s)*(k+.5)/len(q),c))
    _C[i]=(e,V,d);return _C[i]
def boca(ids,t,son=0,grito=1.):
    """forma de la boca en el instante t"""
    for i in ids:
        u=t-INI[i];e,V,d=linea(i)
        if -.04<u<d+.05:
            a=float(np.interp(u+.02,np.arange(len(e))/200,e));T=np.array([q[0] for q in V]);W=np.exp(-((T-u)/.055)**2)+1e-6;W/=W.sum();o=sum(w*np.array(VOC[q[1]]) for w,q in zip(W,V));return dict(ab=float(min(1.05,a*o[0]*1.05*grito)),an=float(1+(o[1]-1)*min(1,a*1.5)),red=float(o[2]*min(1,a*1.4)),son=son)
    return None
def suave(x):x=min(1,max(0,x));return x*x*x*(x*(6*x-15)+10)
class Pista:
    """claves (t, duración, {parámetros}) con aceleración suave"""
    def __init__(s,*K):s.K=sorted(K,key=lambda k:k[0])
    def __call__(s,t):
        o={}
        for t0,d,p in s.K:
            if t<t0:break
            k=suave((t-t0)/d) if d else 1
            for a,v in p.items():
                w=o.get(a,v if not isinstance(v,tuple) else v);o[a]=tuple(x+(y-x)*k for x,y in zip(w,v)) if isinstance(v,tuple) else w+(v-w)*k
        return o
def pestañeo(t,L):
    return max([0]+[max(0,1-abs(t-q)/.085) for q in L])
