import numpy as np, gzip, json, os, functools
import scipy.sparse as sp
import os
D=os.environ.get('MPFB','/home/claude/makehumancommunity/mpfb2')+'/src/mpfb/data/'
def load():
    V=[];VT=[];F={};FT={};g=None
    for l in open(D+'3dobjs/base.obj'):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':VT.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]];a=[int(x[0])-1 for x in q];t=[int(x[1])-1 for x in q]
            if len(a)==3:a.append(a[2]);t.append(t[2])
            F.setdefault(g,[]).append(a);FT.setdefault(g,[]).append(t)
    return np.array(V),np.array(VT),{k:np.array(v) for k,v in F.items()},{k:np.array(v) for k,v in FT.items()}
BASE,UV,FACES,FUV=load();NV=len(BASE)
IDX={}
@functools.lru_cache(None)
def target(name):
    f=D+'targets/'+name+'.target.gz'
    I=[];X=[]
    for l in gzip.open(f,'rt'):
        if l[0]=='#' or not l.strip():continue
        p=l.split();I.append(int(p[0]));X.append([float(x) for x in p[1:4]])
    d=np.zeros((NV,3))
    if I:d[np.array(I)]=np.array(X)
    return d
def shape(T):
    v=BASE.copy()
    for k,w in T.items():
        if k.startswith('*'):  # simetrico: l- y r-
            a,b=k[1:].rsplit('/',1)
            v+=w*(target(a+'/l-'+b)+target(a+'/r-'+b))
        else:v+=w*target(k)
    return v
def catmull(F,n):
    """matriz S (n2 x n) y caras nuevas; F quads (admite triangulos con vertice repetido)"""
    F=np.asarray(F);m=len(F);E={};fe=[]
    for i,f in enumerate(F):
        r=[]
        for a,b in zip(f,np.roll(f,-1)):
            if a==b:r.append(-1);continue
            k=(min(a,b),max(a,b));e=E.setdefault(k,[len(E),[]]);e[1].append(i);r.append(e[0])
        fe.append(r)
    ne=len(E);R=[];C=[];W=[]
    def add(r,c,w):R.append(r);C.append(c);W.append(w)
    fp=n+ne
    for i,f in enumerate(F):
        for v in f:add(fp+i,v,.25)
    Fm=sp.csr_matrix((W,(np.array(R)-fp,C)),shape=(m,n));R=[];C=[];W=[]
    bd=[[] for _ in range(n)];ed=[[] for _ in range(n)];fc=[[] for _ in range(n)]
    rows=[]
    er=[];ec=[];ew=[];efr=[];efc=[];efw=[]
    for (a,b),(e,fs) in E.items():
        if len(fs)==2:
            er+=[e,e];ec+=[a,b];ew+=[.25,.25];efr+=[e,e];efc+=fs;efw+=[.25,.25]
        else:
            er+=[e,e];ec+=[a,b];ew+=[.5,.5];bd[a].append(b);bd[b].append(a)
        ed[a].append(b);ed[b].append(a)
    Em=sp.csr_matrix((ew,(er,ec)),shape=(ne,n))+sp.csr_matrix((efw,(efr,efc)),shape=(ne,m))@Fm
    for i,f in enumerate(F):
        for v in set(f.tolist()):fc[v].append(i)
    vr=[];vc=[];vw=[];wr=[];wc=[];ww=[]
    for v in range(n):
        if bd[v]:
            if len(bd[v])==2:
                vr+=[v]*3;vc+=[v]+bd[v];vw+=[.75,.125,.125]
            else:vr.append(v);vc.append(v);vw.append(1.)
            continue
        k=len(ed[v])
        if k<3:vr.append(v);vc.append(v);vw.append(1.);continue
        vr.append(v);vc.append(v);vw.append((k-3)/k+1/k)
        for u in ed[v]:vr.append(v);vc.append(u);vw.append(1/(k*k))
        q=len(fc[v])
        for f in fc[v]:wr.append(v);wc.append(f);ww.append(1/(k*q))
    Vm=sp.csr_matrix((vw,(vr,vc)),shape=(n,n))+sp.csr_matrix((ww,(wr,wc)),shape=(n,m))@Fm
    S=sp.vstack([Vm,Em,Fm]).tocsr()
    N=[]
    for i,(f,r) in enumerate(zip(F,fe)):
        for j in range(4):
            if r[j]<0:
                continue
            p=j-1
            while r[p]<0:p-=1
            N.append([f[j],n+r[j],fp+i,n+r[p]])
    return S,np.array(N)
def normals(V,F):
    a,b,c,d=[V[F[:,i]] for i in range(4)];n=np.cross(c-a,d-b);N=np.zeros_like(V)
    for i in range(4):np.add.at(N,F[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
