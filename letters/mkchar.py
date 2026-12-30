import sys,json,struct,numpy as np,scipy.sparse as sp
from mhlib import *
from cast import CAST
import cloth
from PIL import Image
RIG=json.load(open(D+'rigs/standard/rig.game_engine.json'));BONES=RIG.get('bones',RIG)
W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights'];BN=list(BONES)
WM=np.zeros((NV,len(BN)))
for i,b in enumerate(BN):
    for v,w in W.get(b,[]):WM[v,i]=w
UNITS=['eye-left-closure','eye-right-closure','eye-left-opened-up','eye-right-opened-up','eye-left-slit','eye-right-slit','eyebrows-left-down','eyebrows-right-down','eyebrows-left-extern-up','eyebrows-right-extern-up','eyebrows-left-inner-up','eyebrows-right-inner-up','eyebrows-left-up','eyebrows-right-up','mouth-compression','mouth-corner-puller','mouth-depression-retraction','mouth-depression','mouth-elevation','mouth-eversion','mouth-open','mouth-parling','mouth-part-later','mouth-protusion','mouth-pursing','mouth-retraction','mouth-upward-retraction','nose-compression']
def img(n):return np.asarray(Image.open(D+f'textures/mpfb_{n}.jpg').convert('L'),float)/255
# uv por vertice (primer uv que aparece)
VUV=np.zeros((NV,2));
for g in FACES:VUV[FACES[g].ravel()]=UV[FUV[g].ravel()]
def samp(im,uv):
    h,w=im.shape;x=np.clip(uv[:,0]*(w-1),0,w-1).astype(int);y=np.clip((1-uv[:,1])*(h-1),0,h-1).astype(int);return im[y,x]
F0=FACES['body']
S1,F1=catmull(F0,NV);S2,F2_=catmull(F1,S1.shape[0]);SS_=(S2@S1).tocsr();SS=SS_
MASK_={n:np.clip(SS_@samp(img(n),VUV),0,1) for n in('lips','eyelids','ears','inside-mouth','fingernails','face')}
SW=SS@WM
def pack(path,meta,arr):
    off=0;blob=b'';A={}
    for k,a in arr.items():
        t={'f4':'f','u4':'I','u2':'H','u1':'B','i2':'h'}[a.dtype.str[1:]];b=a.tobytes();b+=b'\0'*(-len(b)%4);A[k]=[t,off,a.size];blob+=b;off+=len(b)
    h=json.dumps({**meta,'A':A}).encode();h+=b' '*(-len(h)%4);open(path,'wb').write(struct.pack('<I',len(h))+h+blob)
def top4(w):
    i=np.argsort(-w,1)[:,:4];v=np.take_along_axis(w,i,1);v/=np.maximum(v.sum(1,keepdims=True),1e-9);return i.astype('u2'),v.astype('f4')
def tri(F):
    t=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]);return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def grid(g):
    F=FACES['helper-'+g];n=np.unique(F);from collections import defaultdict
    ed=defaultdict(set);cnt=defaultdict(int)
    for f in F:
        for a,b in zip(f,np.roll(f,-1)):ed[a].add(b);ed[b].add(a);cnt[a]+=1
    cor=[i for i in n if len(ed[i])==2]
    # borde corto: camina desde una esquina por el borde
    def walk(c,first):
        p=[c,first]
        while len(ed[p[-1]])==3:
            nx=[x for x in ed[p[-1]] if len(ed[x])<4 and x!=p[-2]];p.append(nx[0])
        return p
    c=min(cor,key=lambda i:abs(BASE[i,0])*1000+BASE[i,2]);w=[walk(c,x) for x in ed[c]];w.sort(key=len);rows=[w[0]];used=set(w[0]);cols=len(n)//len(w[0])
    for k in range(cols-1):
        prev=rows[-1];nx=[]
        for a in prev:
            q=[x for x in ed[a] if x not in used]
            nx.append(q[0])
        used|=set(nx);rows.append(nx)
    return rows
GRIDS={g:grid(g) for g in('l-eyelashes-1','l-eyelashes-2','r-eyelashes-1','r-eyelashes-2')}
ARMS=[BN.index(b) for b in BN if b.split('_')[0] in('hand','thumb','index','middle','ring','pinky','lowerarm','upperarm')]
def make(name,C,lo=False):
    v=shape(C['T']);gy=v[F0.ravel(),1].min();k=C.get('H',1.68)/((v[F0.ravel(),1].max()-gy));off=np.array([0,-gy,0])
    P=lambda x:(x+off)*k
    SS,F2=(S1,F1) if lo else (SS_,F2_);SW=SS@WM;MASK={n:np.clip(SS@samp(img(n),VUV),0,1) for n in('lips','eyelids','ears','inside-mouth','fingernails')} if lo else MASK_;v2=SS@v;J={};S2_ALL=lambda nn,v:np.r_[P(v2[(SW[:,ARMS].sum(1)<.35)]),P(v[15328:18002][WM[15328:18002][:,ARMS].sum(1)<.35])]
    for b in BN:
        h=BONES[b]['head'];t=BONES[b]['tail']
        def jp(q):
            if q.get('strategy')=='CUBE':return P(v[np.unique(FACES[q['cube_name']])].mean(0))
            if q.get('strategy')=='VERTEX':return P(v[q['vertex_index']])
            if q.get('strategy')=='MEAN':return P(v[q['vertex_indices']].mean(0))
            return P(np.array(q['default_position'])[[0,2,1]]*[10,10,-10])
        J[b]=[jp(h).round(5).tolist(),jp(t).round(5).tolist(),BONES[b]['parent']]
    # conservar solo piel visible: cabeza, cuello, escote, manos y antebrazos
    b2=SS@BASE;x,y,z=b2.T;gownish=any(q.get('K')=='gown' for q in C.get('cos',{}).values())
    hw=SW[:,[BN.index(b) for b in BN if b.split('_')[0] in('hand','thumb','index','middle','ring','pinky')]].sum(1)
    keep=((y>4.35)&(np.abs(x)<2.3)|(hw>.02)|((np.abs(x)>2.3)&(y>0))) if gownish else ((y>5.35)&(np.abs(x)<.9)|(hw>.02)|((np.abs(x)>3.95)&(y>0)))
    f=F2[keep[F2].all(1)];u=np.unique(f);mp=-np.ones(len(v2),int);mp[u]=np.arange(len(u));f=mp[f]
    vk=P(v2)[u];si,sw=top4(SW[u]);f1=F1[keep[F1].all(1)] if not lo else None;A=dict(pos=vk.astype('f4'),tri=tri(f).astype('u4'),si=si,sw=sw,rest=(b2[u]).astype('f4'))
    if not lo:A['tri1']=tri(mp[f1]).astype('u4')
    A['mask']=(np.stack([MASK[n][u] for n in('lips','eyelids','ears','inside-mouth')],1)*255).astype('u1');A['nail']=(MASK['fingernails'][u]*255).astype('u1')
    meta=dict(name=name,lo=int(lo),J=J,bones=BN,k=k,units=UNITS,H=C.get('H',1.68))
    # ayudas: dientes, lengua, ojos, pestanas  (S1 para suavizar)
    hs={}
    for g in('helper-upper-teeth','helper-lower-teeth','helper-tongue'):
        n=np.unique(FACES[g]);m=-np.ones(NV,int);m[n]=np.arange(len(n));s,ff=catmull(m[FACES[g]],len(n));hs[g]=(n,s)
        A[g[7:]+'_p']=(P(s@v[n])).astype('f4');A[g[7:]+'_t']=tri(ff).astype('u4')
    for s,g in(('L','helper-l-eye'),('R','helper-r-eye')):
        n=np.unique(FACES[g]);q=P(v[n]);c=(q.max(0)+q.min(0))/2;meta['eye'+s]=[c.round(5).tolist(),float((q.max(0)-q.min(0)).mean()/2)]
    for g in('l-eyelashes-1','l-eyelashes-2','r-eyelashes-1','r-eyelashes-2'):
        n=np.unique(FACES['helper-'+g]);m=-np.ones(NV,int);m[n]=np.arange(len(n));A[g+'_p']=P(v[n]).astype('f4');meta.setdefault('grid',{})[g]=[[int(m[i]) for i in r] for r in GRIDS[g]];hs['helper-'+g]=(n,None)
    M={}
    for i,un in enumerate(UNITS):
        d=target('expression/units/caucasian/'+un)*k;e=(SS@d)[u];n=np.where(np.abs(e).max(1)>1e-5)[0];A[f'm{i}_i']=n.astype('u4');A[f'm{i}_d']=e[n].astype('f4')
        for g,(nn,s) in hs.items():
            q=d[nn] if s is None else s@d[nn]
            if np.abs(q).max()>1e-5:A[f'm{i}_{g[7:]}']=q.astype('f4')
    for j,(cn,cc) in enumerate(C.get('cos',{}).items()):
        O=cloth.garment(v,WM,BN,cc,k,lo);cv=P(np.concatenate(O.v));w=np.concatenate(O.w);si,sw=top4(w);t=f'c{j}_'
        A[t+'pos']=cv.astype('f4');A[t+'tri']=np.concatenate(O.t).astype('u4');A[t+'si']=si
        if O.t1:A[t+'tri1']=np.concatenate(O.t1).astype('u4')
        A[t+'sw']=sw;A[t+'rest']=np.concatenate(O.r).astype('f4');A[t+'id']=np.concatenate(O.id).astype('u1');A[t+'cf']=np.concatenate(O.cf).astype('f4')
        meta.setdefault('cos',{})[cn]=dict(i=j,K=cc.get('K','dress'),skirt=[int(O.skirt[0]),int(O.skirt[1]),float((O.skirt[2]+off[1])*k)])
    # mapas de profundidad del torso (delante / detras) para apoyar el pelo
    nn=np.r_[np.arange(0,13380),np.arange(15328,18002)];a=S2_ALL(nn,v);xx=a[:,0];yy=a[:,1];zz=a[:,2];GX=np.linspace(-.26,.26,53);y0=C.get('H',1.68)*.58;GY=np.linspace(y0,y0+.45,46);zf=np.full((46,53),-9.);zb=np.full((46,53),9.);ix=np.round((xx+.26)/.01).astype(int);iy=np.round((yy-y0)/.01).astype(int);ok=(ix>=0)&(ix<53)&(iy>=0)&(iy<46);np.maximum.at(zf,(iy[ok],ix[ok]),zz[ok]);np.minimum.at(zb,(iy[ok],ix[ok]),zz[ok])
    from scipy.ndimage import grey_dilation,gaussian_filter
    for M_,sg in((zf,1),(zb,-1)):
        q=np.where(np.abs(M_)>5,-9,M_*sg)
        for _ in range(3):q=np.where(q<-5,grey_dilation(q,3),q)
        ok2=q>-5;g=gaussian_filter(np.where(ok2,q,0),1.6)/np.maximum(gaussian_filter(ok2.astype(float),1.6),1e-3);M_[:]=np.where(ok2,np.maximum(g,q-.004),-9)*sg
    A['zf']=zf.astype('f4');A['zb']=zb.astype('f4');meta['zy0']=y0
    pack(f'ch/{"lo_" if lo else ""}{name}.bin',meta,A);print(name,len(u),len(f)*2,{k:(a.size) for k,a in list(A.items())[:3]})
if __name__=='__main__':
    for g in GRIDS:print(g,len(GRIDS[g]),len(GRIDS[g][0]),BASE[GRIDS[g][6]].round(3).tolist())
    for n in sys.argv[1:] or CAST:make(n,CAST[n])
    for n in('F','C','M','T','K','J'):
        if len(sys.argv)<2 or n in sys.argv:make(n,CAST[n],True)
