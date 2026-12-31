import numpy as np
from mhlib import *
TI=np.arange(15328,18002);TF=FACES['helper-tights']-15328
A1,G1=catmull(TF,len(TI));A2,G2=catmull(G1,A1.shape[0]);AT=(A2@A1).tocsr()
BT=AT@BASE[TI]
def cen(j):return BASE[np.unique(FACES[j])].mean(0)
def armparam(b):
    s=np.zeros(len(b))
    x=b*np.array([1,1,1]);x=np.c_[np.abs(b[:,0]),b[:,1],b[:,2]]
    P=[cen('joint-l-shoulder'),cen('joint-l-elbow'),cen('joint-l-hand')]
    d0=P[1]-P[0];t0=((x-P[0])@d0)/(d0@d0);d1=P[2]-P[1];t1=((x-P[1])@d1)/(d1@d1)
    return np.where(t0<1,t0,1+np.clip(t1,0,1.3))
SA=armparam(BT)
rs=np.random.RandomState(4)
def noise(p,f,seed=0):
    r=np.random.RandomState(seed);o=0
    for i in range(5):
        k=r.normal(size=3)*f;o=o+np.sin(p@k+r.rand()*6.28)
    return o/5
class Fa(np.ndarray):pass
def sub(keep,F,F1=None):
    f=F[keep[F].all(1)];u=np.unique(f);m=-np.ones(len(keep),int);m[u]=np.arange(len(u));r=m[f].view(Fa);r.f1=None
    if F is G2:r.f1=m[G1[(m[G1]>=0).all(1)]]
    return u,r
def tri(F):return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
class Out:
    def __init__(s):s.v=[];s.t=[];s.w=[];s.r=[];s.id=[];s.cf=[];s.t1=[];s.n=0
    def add(s,v,f,w,r,i,cut=None,tf=None,ib=1,f1=None):
        f1=getattr(f,'f1',None) if f1 is None else f1;f=np.asarray(f)
        if f1 is None:f1=f
        s.t1.append(tri(np.asarray(f1))+s.n);s.v.append(v);s.t.append(tri(f)+s.n);s.w.append(w);s.r.append(r);s.id.append(np.broadcast_to(np.asarray(i,float),(len(v),)));n=len(v);s.cf.append(np.c_[np.ones(n) if cut is None else np.clip(cut,-1,1),-np.ones(n) if tf is None else np.clip(tf,-1,1),np.full(n,ib)]);s.n+=len(v)
def grid_faces(nu,nv,closed=True):
    F=[]
    for j in range(nv-1):
        for i in range(nu if closed else nu-1):
            a=j*nu+i;b=j*nu+(i+1)%nu;F.append([a,b,b+nu,a+nu])
    return np.array(F)
def ndi(k,F):
    q=k[F].any(1);o=np.zeros(len(k),bool);o[F[q].ravel()]=True;return o
AT2,G2_,BT2,SA2=AT,G2,BT,SA
BT1=A1@BASE[TI];SA1=armparam(BT1)
def garment(v,WM,BN,C,k,lo=False):
    AT,G2,BT,SA=(A1.tocsr(),G1,BT1,SA1) if lo else (AT2,G2_,BT2,SA2)
    return _g(v,WM,BN,C,k,lo,AT,G2,BT,SA)
def _g(v,WM,BN,C,k,lo,AT,G2,BT,SA):
    """v: malla completa en dm (con y original); devuelve capas en dm"""
    ARM=[BN.index(b) for b in BN if b.split('_')[0] in('hand','thumb','index','middle','ring','pinky','lowerarm','upperarm')];LEG=[BN.index(b) for b in BN if b.split('_')[0] in('thigh','calf','foot','ball')]
    W=AT@WM[TI];arm=W[:,ARM].sum(1);leg=W[:,LEG].sum(1);T=AT@v[TI];N=normals(T,G2);b=BT;x,y,z=np.abs(b[:,0]),b[:,1],b[:,2];s=SA;O=Out();isA=arm>.42
    # abombado lateral de hombro suave
    K=C.get('K','dress');male=K in('suit','vest')
    pel=np.zeros((1,W.shape[1]));pel[0,BN.index('pelvis')]=1
    def ang(p,q,n=360):  # angulo alrededor del brazo (aprox)
        return np.arctan2(p[:,2]-.2,p[:,1])
    if not male:
        gown=K=='gown';puff=C.get('puff',.55 if not gown else .5);sl=C.get('sleeve',.50 if gown else 1.86)
        cin=C.get('cinch',.13);zc=.52
        T=T.copy();g=np.exp(-((T[:,1]-C.get('wy',2.25))/.85)**2)*(1-arm);T[:,0]*=1-cin*g;T[:,2]=zc+(T[:,2]-zc)*(1-cin*1.1*g)
        off=np.full(len(T),.05)
        a=ss(.3,.62,arm)*(1 if True else 0)
        if gown:off=off+a*puff*np.exp(-((s-.18)/.22)**2)*(ss(sl+.06,sl-.12,s))
        else:off=off+a*(puff*np.exp(-((s-.26)/.27)**2)+C.get('bishop',.16)*np.exp(-((s-1.52)/.20)**2)+.05*(1-ss(1.6,1.8,s)))
        fl=np.sin(np.arctan2(b[:,2]-.15,y-(5.3-1.0*np.clip(s,0,2)))*9+3*s)*.5+.5*noise(b,3.1,2)
        off=off+a*.035*fl*np.exp(-((s-(.2 if gown else .35))/.5)**2)
        fr=(z>0)&(arm<.4)
        off=off+np.where(fr,C.get('pouter',.10)*np.exp(-((T[:,1]-2.95)/.55)**2)*(1-arm),0)+.018*noise(b,2.2,5)*(1-arm)*np.exp(-((T[:,1]-2.9)/.9)**2)
        P=T+N*off[:,None]
        s=np.where(isA,s,np.minimum(s,.3));y0=b[:,1];neckf=np.minimum(.66-x,y0-5.60);neckf=np.where(arm>.3,-1,neckf)
        cut=np.minimum(y0-1.35,sl-s)
        if gown:
            nl=np.where(b[:,2]>.25,C.get('neck',4.62)+.10*np.clip(x,0,3)**2+.10*np.exp(-(x/.25)**2),5.05+.08*x**2);nl=nl+ss(.2,.75,arm)*3;cut=np.minimum(cut,nl-y0)
            cut=np.minimum(cut,np.where(arm<.7,np.maximum(5.30-y0,(x-1.62)),1));tf=np.maximum(.15-(nl-y0),np.where(isA,s-(sl-.10),-1))
        else:
            cut=np.minimum(cut,6.10-y0);tf=np.maximum(neckf,np.where(isA,s-1.70,-1))
            if C.get('yoke',1):
                yk=4.40+.10*(x/1.2)**2;tf=np.maximum(tf,np.minimum(np.minimum(y0-yk,(1.22-x)),(.34-arm)))
        u,f=sub(ndi(cut>0,G2),G2);O.add(P[u],f,W[u],b[u],0,cut[u],tf[u],1)
        # fajin
        wy=C.get('wy',2.25);sel=(np.abs(T[:,1]-wy)<.16)&(arm<.2);q=T[sel];wa=q[:,0].max()+.10;wz1=q[:,2].max()+.09;wz0=q[:,2].min()-.09;cz=(wz1+wz0)/2;wb=(wz1-wz0)/2
        nu=96;th=np.linspace(0,2*np.pi,nu,endpoint=False);R=[]
        for j,(yy,o) in enumerate([(-.30,.03),(-.28,.07),(-.12,.085),(.05,.08),(.2,.09),(.27,.075),(.29,.03)]):
            R.append(np.c_[(wa+o)*np.sin(th),np.full(nu,wy+yy)+.05*np.cos(th),cz+(wb+o)*np.cos(th)])
        V=np.concatenate(R);sp1=np.zeros((1,W.shape[1]));sp1[0,BN.index('spine_01')]=.6;sp1[0,BN.index('pelvis')]=.4
        O.add(V,grid_faces(nu,7),np.repeat(sp1,len(V),0),V,2)
        # falda
        nu,nv=(84,24) if lo else (168,46);th=np.linspace(0,2*np.pi,nu,endpoint=False);R=[];ID=[];gy=-8.17;top=wy-.12;full=C.get('full',1.0);hx=C.get('hip',2.02)
        ph=noise(np.c_[np.cos(th),np.sin(th),0*th],2.0,8)*1.3
        for j in range(nv):
            t=j/(nv-1);yy=top+(gy-top)*t;h=(top-yy)
            hp=ss(0,1.0,h/2.0);ax=wa+.03+(hx-wa)*hp**.75;bf=wb+.03+(1.36-wb)*hp;bb=wb+.03+(1.55-wb)*hp**.8
            fl=ss(.12,1,t);ax=ax+full*1.35*fl;bf=bf+full*1.0*fl;bb=bb+full*(1.75+C.get('train',0)*ss(.6,1,t)*2)*fl
            bz=np.where(np.cos(th)>0,bf,bb);am=(.012+.11*ss(.05,.9,t))*C.get('fold',1.0)
            fo=1+am*(.62*np.sin(th*11+ph*1.2)+.38*np.sin(th*23+ph*2+1))*(1-.35*np.maximum(np.cos(th),0))
            if t<.12:fo=fo+.012*np.sin(th*46)*(1-t/.12)
            R.append(np.c_[ax*np.sin(th)*fo,np.full(nu,yy),cz*(1-.6*hp)-.0+bz*np.cos(th)*fo]);ID.append(np.full(nu,3. if (C.get('band') and .86<t<.90 or C.get('band') and .93<t<.95) else 0.))
        V=np.concatenate(R);O.add(V,grid_faces(nu,nv)[:,::-1],np.repeat(pel,len(V),0),V,np.concatenate(ID),f1=None if lo else np.array([[j*nu+i,(j+3)*nu+i,(j+3)*nu+(i+2)%nu,j*nu+(i+2)%nu] for j in range(0,nv-3,3) for i in range(0,nu,2)]))
        O.skirt=(sum(len(a) for a in O.v[:-1]),len(V),top)
    else:
        T=T.copy();shape_l=ss(.0,.5,arm)
        # camisa
        off=np.full(len(T),.055);sl=1.93
        aw=ss(.25,.75,arm)
        if K=='vest':off=off+aw*(.05+.10*np.exp(-((s-1.52)/.24)**2)+.03*noise(b,3.3,2))
        s=np.where(isA,s,np.minimum(s,.3));y0=b[:,1];nk_=np.minimum(.72-x,y0-5.50);nk_=np.where(arm>.3,-1,nk_)
        off=off+.055*ss(-.03,.05,nk_)
        if K=='suit':off=np.where((x>1.0)&(s<1.55),off*(1-ss(1.0,1.25,x))-.01,off)
        P=T+N*off[:,None];cut=np.minimum(np.minimum(y0-1.5,6.02-y0),sl-s)
        if K=='suit':cut=np.minimum(cut,np.where(isA,s-1.70,np.where(y0<5.0,1.12-x,1)))
        tf=np.maximum(nk_,np.where(isA,s-1.76,-1));u,f=sub(ndi(cut>0,G2),G2);O.add(P[u],f,W[u],b[u],1,cut[u],tf[u],4)
        jk=K=='suit';vb=C.get('vb',2.9 if jk else 3.45);vt=5.62;vw=(.70 if jk else .74)*np.clip((y0-vb)/(vt-vb),0,1.2)**(.85 if jk else .8)
        off=(.115+.015*np.exp(-((s-.05)/.25)**2)-.03*ss(.3,.8,arm)) if jk else np.full(len(T),.13)
        off=off+(aw*(.03+.03*noise(b,2.5,3)*ss(.6,1.2,s)) if jk else 0)
        fr=(b[:,2]>.0);d=x-vw;d=np.where(fr&(y0>vb-.4),np.where(y0>vb,d,np.maximum(d,(vb-y0))),1)
        lw=.52*ss(vb-.05,vb+1.5,y0)*(1-.55*ss(4.9,5.5,y0))+.03;lap=np.where(fr&(y0>vb-.1)&(arm<.35),lw-d,-1)
        off=off+(.035*ss(-.02,.05,lap) if jk else 0)
        waist=np.exp(-((T[:,1]-2.4)/.9)**2)*(1-arm)*(.03 if jk else .015);P=T+N*(off-waist)[:,None]
        cut=np.minimum(d+.35,np.minimum(y0-(1.2 if jk else 1.15),np.maximum(5.74-y0,x-.62)+.35));cut=np.minimum(cut,1.86-s)
        if not jk:cut=np.minimum(cut,.60-arm)
        tf=lap if jk else -np.ones(len(T));u,f=sub(ndi(cut>0,G2),G2);O.add(P[u],f,W[u],b[u],0,cut[u],tf[u],2)
        # pantalon y zapatos
        off=.09+.05*ss(.5,-5,b[:,1]);P=T+N*off[:,None];pj=[v[np.unique(FACES[q])].mean(0) for q in('joint-l-upper-leg','joint-l-knee','joint-l-ankle')];yy=T[:,1];tt=np.clip((pj[0][1]-yy)/(pj[0][1]-pj[2][1]),0,1);tk=(pj[0][1]-pj[1][1])/(pj[0][1]-pj[2][1])
        axx=np.interp(tt,[0,tk,1],[pj[0][0],pj[1][0],pj[2][0]]);axz=np.interp(tt,[0,tk,1],[pj[0][2]+.15,pj[1][2]-.0,pj[2][2]+.05]);sg=np.sign(b[:,0]+1e-9);dx=P[:,0]*sg-axx;dz=P[:,2]-axz;r=np.hypot(dx,dz)+1e-6;Rt=np.interp(tt,[0,.25,tk,1],[1.02,.98,.80,.68])*(1+.035*noise(b,1.9,6));kk=ss(.10,.26,tt)*.85;nr=r*(1-kk)+Rt*kk;P=P.copy();P[:,0]=(axx+dx*nr/r)*sg;P[:,2]=axz+dz*nr/r
        cut=np.minimum(np.minimum((1.35 if jk else 1.95)-b[:,1],b[:,1]+7.62),.3-arm);u,f=sub(ndi(cut>0,G2),G2);O.add(P[u],f,W[u],b[u],3,cut[u])
        keep=b[:,1]<-7.15;P=T+N*.09;P[:,1]=np.maximum(P[:,1],v[F0_MIN()][1]+.005);u,f=sub(keep,G2);O.add(P[u],f,W[u],b[u],5)
        if jk:
            sel=(np.abs(b[:,1]-1.5)<.12)&(arm<.2);q=T[sel];wa=q[:,0].max()+.09;wz1=q[:,2].max()+.09;wz0=q[:,2].min()-.09;cz=(wz1+wz0)/2;wb=(wz1-wz0)/2;yt=q[:,1].mean()+.25
            sel=(np.abs(b[:,1]+.4)<.25)&(arm<.2);q=T[sel];ha=q[:,0].max()+.24;hz1=q[:,2].max()+.24;hz0=q[:,2].min()-.24
            def hug(Q,k,yy):  # el arranque de la falda del chaque sigue el contorno real de la cintura
                nb=T[(np.abs(T[:,1]-yy)<.14)&(arm<.2)];a=np.arctan2(nb[:,0],nb[:,2]-cz);rr=np.hypot(nb[:,0],nb[:,2]-cz);qa=np.arctan2(Q[:,0],Q[:,2]-cz);qr=np.hypot(Q[:,0],Q[:,2]-cz)
                dd=np.abs((qa[:,None]-a[None]+np.pi)%(2*np.pi)-np.pi);wt=np.exp(-(dd/.10)**2)+1e-9;rn=(wt*rr[None]).sum(1)/wt.sum(1)+.125
                n2=qr*(1-k)+np.minimum(rn,qr+.2)*k;n2=np.maximum(n2,rn*(1-0*k)) if k>0 else n2
                Q=Q.copy();Q[:,0]=n2*np.sin(qa);Q[:,2]=cz+n2*np.cos(qa);return Q
            nu=97;gap=.035;th=np.linspace(gap,2*np.pi-gap,nu);R=[];nv=16;tail=C.get('tail',0)
            for j in range(nv):
                t=j/(nv-1);yy=yt+(-1.25-yt)*t;q=ss(0,.75,t);ax=wa+(ha-wa)*q+.05*t;c2=cz+((hz1+hz0)/2-cz)*q;bb=wb+((hz1-hz0)/2-wb)*q+.05*t
                nb=T[(np.abs(T[:,1]-yy)<.16)&(arm<.2)];zb=max(0 if j==0 else zb,(c2-nb[:,2].min()+.33) if len(nb) else 0,bb);zq=max(0 if j==0 else zq,(nb[:,2].max()+.17-c2) if len(nb) else 0,bb);ax=max(ax,(np.abs(nb[:,0]).max()+.13) if len(nb) and yy>-.6 else 0);cut=gap+(.16+.45*tail)*t**2.5;tt=cut+(th-gap)/(2*np.pi-2*gap)*(2*np.pi-2*cut);se=lambda v:np.sign(v)*np.abs(v)**(1-.30*ss(0,.5,t));R.append(np.c_[ax*se(np.sin(tt)),yy-tail*3.2*t*ss(1.9,2.8,np.minimum(tt,2*np.pi-tt)),c2+np.where(np.cos(tt)<0,zb,zq)*se(np.cos(tt))]);R[-1]=hug(R[-1],1-ss(.0,.42,t),yy)
            V=np.concatenate(R);w=np.repeat(pel,len(V),0);tA=np.repeat(np.linspace(0,1,nv),nu);fz=ss(-.3,.8,(V[:,2]-cz)/bb.mean() if np.ndim(bb) else (V[:,2]-cz)/bb)*ss(.25,.7,tA);
            for side,bn in((1,'thigh_l'),(-1,'thigh_r')):
                q=fz*ss(-.25,.25,V[:,0]*side);w[:,BN.index(bn)]+=q;w[:,BN.index('pelvis')]-=q
            O.add(V,grid_faces(nu,nv,False)[:,::-1],w,V,0)
        O.skirt=(0,0,0)
    O.waist=0
    return O
def F0_MIN():return int(FACES['body'].ravel()[BASE[FACES['body'].ravel(),1].argmin()])
