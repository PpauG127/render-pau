# captura de movimiento CMU -> pistas de torso, cabeza y brazos en el espacio del personaje
import numpy as np,json,sys,os
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d as gf
SRC=os.environ.get('CMU','/home/claude/cmu')
def load(f):
    L=open(f'{SRC}/{f}.bvh').read().split('\n');N=[];st=[];i=0
    while not L[i].startswith('MOTION'):
        w=L[i].split()
        if w:
            if w[0] in('ROOT','JOINT'):N.append(dict(n=w[1],p=st[-1] if st else -1));st.append(len(N)-1)
            elif w[0]=='End':st.append(-9)
            elif w[0]=='OFFSET' and st[-1]!=-9:N[st[-1]]['o']=np.array(list(map(float,w[1:])))
            elif w[0]=='CHANNELS':N[st[-1]]['c']=w[2:]
            elif w[0]=='}':st.pop()
        i+=1
    n=int(L[i+1].split()[1]);dt=float(L[i+2].split()[2]);M=np.array([list(map(float,x.split())) for x in L[i+3:i+3+n]]);return N,dt,M
def fk(N,M):
    G={};P={};k=0
    for j,b in enumerate(N):
        c=b['c'];v=M[:,k:k+len(c)];k+=len(c);o=np.repeat(b['o'][None],len(M),0)
        if len(c)==6:o=v[:,:3];v=v[:,3:];c=c[3:]
        r=R.from_euler(''.join(x[0] for x in c),v,degrees=True)
        if b['p']<0:G[j]=r;P[j]=o
        else:G[j]=G[b['p']]*r;P[j]=P[b['p']]+G[b['p']].apply(o)
    nm={b['n']:j for j,b in enumerate(N)};return {n:G[j] for n,j in nm.items()},{n:P[j] for n,j in nm.items()}
def track(f,a=0,b=None,fps=30,yawtau=1.2,mir=False):
    N,dt,M=load(f);G,P=fk(N,M);D={n:g*g[0].inv() for n,g in G.items()}
    leg=np.linalg.norm(P['LeftUpLeg'][0]-P['LeftLeg'][0])+np.linalg.norm(P['LeftLeg'][0]-P['LeftFoot'][0])
    ix=np.arange(1+int(a/dt),len(M) if b is None else min(len(M),int(b/dt)));sg=lambda s:s/dt
    # rumbo
    fw=D['Hips'].apply([0,0,1]);yw=np.unwrap(np.arctan2(fw[:,0],fw[:,2]));yw=gf(yw,sg(yawtau));H=R.from_rotvec(np.c_[yw*0,-yw,yw*0])
    hp=P['Hips'];off=hp-np.c_[gf(hp[:,0],sg(yawtau)),np.full(len(hp),np.percentile(hp[1:,1],80)),gf(hp[:,2],sg(yawtau))];off=H.apply(off)/leg
    pel=H*D['Hips'];che=H*D['Spine1'];hd=che.inv()*(H*D['Head']);out=[off,pel.as_rotvec(),che.as_rotvec(),hd.as_rotvec()]
    for s,S in((1,'Left'),(-1,'Right')):
        sh,el,wr=P[S+'Arm'],P[S+'ForeArm'],P[S+'Hand'];L=np.linalg.norm(sh[0]-el[0])+np.linalg.norm(el[0]-wr[0]);ic=che.inv()*H
        w=ic.apply(wr-sh)/L;e=ic.apply(el-sh)/L;u=w/np.linalg.norm(w,axis=1)[:,None];e=e-u*(e*u).sum(1)[:,None];ne=np.linalg.norm(e,axis=1)[:,None]
        # codo casi recto: polo estable
        e0=np.array([s*.35,-.55,-.75]);e=e+e0*np.clip(.10-ne,0,.1);e/=np.linalg.norm(e,axis=1)[:,None]
        h=ic*D[S+'Hand'];y=h.apply([s,0,0]);z=h.apply([0,-1,0]);out+=[w,e,y,z]
    X=np.concatenate(out,1);X=gf(X,sg(.035),axis=0)[ix];t=np.arange(0,len(ix)*dt,1/fps);q=np.array([np.interp(t,np.arange(len(ix))*dt,X[:,k]) for k in range(X.shape[1])]).T
    return q
if __name__=='__main__':
    for f in sys.argv[1:]:
        q=track(f);v=np.linalg.norm(np.diff(q[:,12:15],axis=0),axis=1)*30
        print(f,len(q)/30,'pel',np.abs(q[:,:3]).max(0).round(2),'chestpitch',np.degrees(q[:,6]).mean().round(1),'Lw',q[:,12:15].mean(0).round(2),'Rw',q[:,24:27].mean(0).round(2),'vL %.2f vR %.2f'%(v.mean(),(np.linalg.norm(np.diff(q[:,24:27],axis=0),axis=1)*30).mean()),'Lz',q[:,21:24].mean(0).round(1))
