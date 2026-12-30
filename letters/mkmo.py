import numpy as np,json
from mc import track
C={'talkA':('18_08',.3,None),'talkB':('19_08',.3,None),'teach':('80_14',1.5,13.5),'angA':('18_11',.5,None),'angB':('19_11',.5,None),'angC':('80_48',1.2,8.6),'idleA':('40_10',3,47),'idleB':('40_11',3,46),'idleC':('77_02',.6,7.4),'cryA':('80_45',1.8,12),'cryB':('80_46',1.8,12),'laughA':('80_44',1.2,6.8),'sad':('79_71',1.2,8),'scare':('79_73',1.2,6.6),'happy':('80_43',1.2,7.2)}
B=[];M={};o=0
for k,(f,a,b) in C.items():
    q=track(f,a,b);x=30
    if len(q)<150:x=20
    # bucle: funde el final con el principio
    w=(.5-.5*np.cos(np.linspace(0,np.pi,x)))[:,None];h=q[:-x].copy();h[:x]=q[-x:]*(1-w)+q[:x]*w;q=h
    m=q[:,:12].mean(0);q[:,:12]-=m;act=np.linalg.norm(np.diff(q[:,12:15],axis=0),axis=1)+np.linalg.norm(np.diff(q[:,24:27],axis=0),axis=1)
    B.append(np.clip(np.round(q*8000),-32767,32767).astype('<i2'));M[k]=dict(o=o,n=len(q));o+=len(q);print(k,len(q)/30,'arm',(act.mean()*30).round(2),'Lmax y',q[:,13].max().round(2),q[:,25].max().round(2),'dev',np.abs(q[:,:12]).max(0).round(2))
np.concatenate(B).tofile('mocap.bin');json.dump(M,open('mocap.json','w'));print(o*72//1000,'KB')
