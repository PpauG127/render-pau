"""El planeta con América de frente a cada hora del vídeo. python globo.py out W spp nombre,..."""
from planeta import *;import sys
FASE={"g0":18,"g1":25,"g2":33,"g3":42,"g4":50,"g5":58,"g6":68,"g7":80,"g9":108,"g10":130,"g11":165,"g13":262,"g14":285,"g15":300,"g17":322,"g18":335,"g20":350,"titulo":72}
def monta_am(sol_):
    limpia();SOLN[0]=tuple(sol_);D=paises();cielo();S={}
    S["oc"]=esfera("oceano",R,m_oceano());mt=m_tierra();S["tierra"]=mt
    prot={}
    ref=base(-65,10)[2];T=[]
    for n,P in D.items():
        if n in prot or n=="Antarctica":continue
        big=max(P,key=lambda p:np.ptp(p[0][:,0])*np.ptp(p[0][:,1]))[0];c=((big[:,0].min()+big[:,0].max())/2,(big[:,1].min()+big[:,1].max())/2)
        if xyz(*c)@ref<-.12:continue
        try:d=losa(P,c,"globo",area=3e-5,canto=.0035,relieve=.24,alto=.045,sim=.0006,hueco=.0007,amin=2e-5,paso=.006);T.append(d)
        except Exception as e:print("sin",n,e)
    o=0;V=[];F=[];U=[]
    for d in T:V.append(d["v"]);F.append(d["f"]+o);U.append(d["uv2"]);o+=len(d["v"])
    S["resto"]=obj("resto",mesh("resto",np.concatenate(V),np.concatenate(F),{"mundo":np.concatenate(U)}),mt)
    for n,(a,c) in prot.items():
        k=dict(area=5e-6,canto=.011,relieve=.26,alto=.13,sim=.0005,hueco=.0008,amin=2e-5,paso=.004)
        if n=="Luxembourg":k=dict(area=2e-9,canto=.0009,relieve=0,alto=.055,paso=.0002)
        if n=="Kazakhstan":k.update(alto=.09)
        S[n]=pais(n,D,n,c,"globo",m_esmalte("esm"+a,a),**k)
    S["nubes"]=esfera("nubes",R+.42,m_nubes([]));S["aire"]=esfera("aire",R*1.06,m_aire(tuple(sol_)),192,96)
    for q in(S["aire"],):q.visible_shadow=False;q.visible_diffuse=False;q.visible_glossy=False
    S["sol"]=sol("sol",sol_,5.2,(1.,.80,.58),.8);S["fill"]=sol("fill",xyz(100,30),.42,(.45,.62,1.),20);S["fill"].data.specular_factor=.12;S["cam"]=camara();bpy.context.scene.camera=S["cam"];return S

if __name__=="__main__":
    a=sys.argv
    import time
    for n in a[4].split(","):
        t=time.time();f=FASE[n];s=xyz(np.array([-62.+f]),np.array([14.]))[0];monta_am(s/np.linalg.norm(s));S=bpy.context.scene;W=int(a[2]);motor(W,W*9//16,int(a[3]),False,.45);nc=min(abs(f),abs(360-f));bpy.data.objects["fill"].data.energy=.55 if nc<90 else .22;c=S.camera;c.data.lens=35 if n!="titulo" else 40
        q=xyz(-70,-4 if n!="titulo" else 8);mira(c,q*27.5,q*0+np.array([0,0,-.1]))
        S.render.image_settings.color_mode="RGB";S.render.filepath=f"{a[1]}/{n}.png";bpy.ops.render.render(write_still=True);print("F globo",n,round(time.time()-t,1),flush=True)
