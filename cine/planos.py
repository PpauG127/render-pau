import sys,time,json;from guion3d import *;import random
k=int(sys.argv[1]);fa,fb=int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4];ESC=float(sys.argv[5]) if len(sys.argv)>5 else 1;SPP=int(sys.argv[6]) if len(sys.argv)>6 else 24;PASO=int(sys.argv[7]) if len(sys.argv)>7 else 1
A0,B0,DEC=PL[k]
if DEC=="A":from planeta import *;S=monta()
else:from estudio import *;S=monta()
SC=bpy.context.scene;cam=S["cam"];T0=A0/FPS;FR=range(A0-1,B0+2);rn=np.random.default_rng(k);BOCAS=[]
def tm(f):return f/FPS
def ruido(t,s,v=1.):return math.sin(t*2.1*v+s)*.5+math.sin(t*3.7*v+s*2.3)*.3+math.sin(t*6.1*v+s*.7)*.2
def key(o,f,*a):
    for q in a:o.keyframe_insert(q,frame=f)
def anim_cam(fn):
    for f in FR:
        t=tm(f);r=fn(t);mira(cam,r["p"],r["a"],r.get("up",(0,0,1)),r.get("rol",0));cam.data.lens=r.get("l",35);key(cam,f,"location","rotation_quaternion");cam.data.keyframe_insert("lens",frame=f)
        if "df" in r:cam.data.dof.use_dof=True;cam.data.dof.focus_distance=r["df"];cam.data.dof.aperture_fstop=r.get("fs",2.);cam.data.dof.keyframe_insert("focus_distance",frame=f)
def anim_cara(c,pista,voz=(),pes=(),son=None,grito=1.,extra=None):
    def est(t):
        e=pista(t);e["cierra"]=min(1,e.get("cierra",.12)+pestañeo(t,pes)*(1-e.get("cierra",.12)));b=boca(voz,t,e.get("son",0) if son is None else son,grito);e.update(b or dict(ab=e.get("ab",0)));return extra(t,e) if extra else e
    for f in FR:c.pose(est(tm(f)),f)
    BOCAS.append((c,est))
def dirs(*q):return xyz(q[0],q[1])
def slerp(a,b,u):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);w=math.acos(max(-1,min(1,float(a@b))));return a if w<1e-6 else (math.sin((1-u)*w)*a+math.sin(u*w)*b)/math.sin(w)
def alfa(o,f,v):o.color=(1,1,1,v);o.keyframe_insert("color",frame=f)
def rocas(n,esc,mat):
    O=[]
    for i in range(n):
        P,F=_uvs(1,7,5);P=P*(1+rn.normal(0,.22,P.shape)*(np.abs(P[:,2:])<.95));O.append(obj(f"roca{i}",mesh("roca",P*rn.uniform(.35,1)*esc,F,suave=False),mat))
    return O
from cine import _uvs
RUSP=Pista((0,0,dict(cierra=1.,sube=.35,ceja=-.3,enfado=0,asim=0,son=.15,mira=(.05,-.45))),(.28,.42,dict(cierra=.16,sube=.05,ceja=.35)),(1.25,.3,dict(mira=(0,-.62),son=.75,cierra=.24,ceja=.25)),(4.1,.25,dict(enfado=.42,son=.8,cierra=.30,asim=.16,ceja=.15)),(5.95,.3,dict(enfado=0,son=1.,cierra=.62,sube=.35,ceja=.35)),(7.15,.10,dict(cierra=-.05,sube=0,ceja=.95,son=0.,asim=0,mira=(0,-.5))),(7.62,.10,dict(mira=(-.6,-.4))),(7.98,.10,dict(mira=(.6,-.4))),(8.25,.2,dict(ceja=.25,asim=.3,enfado=.22,cierra=.12,son=-.25)),(8.85,.12,dict(mira=(-.5,-.55))),(9.3,.12,dict(mira=(.3,-.6))),(9.85,.12,dict(mira=(-.25,-.95),ceja=.8,cierra=0.,son=-.2)))
if DEC=="A":
    CHNP=Pista((0,0,dict(cierra=.35,mira=(-.2,-.35),son=.1,ceja=0,enfado=0)),(18.25,.1,dict(cierra=-.08,ceja=1.,son=-.5,mira=(-.75,.1))),(18.8,.45,dict(mira=(-.45,-.75))),(19.4,.15,dict(mira=(-.05,-.62),ceja=.9)))
    if k==7:RUSP=Pista((0,0,dict(cierra=.2,mira=(-.3,-.6),son=0,ceja=.1)),(18.25,.1,dict(cierra=-.05,ceja=1.,son=-.6,mira=(-.55,-.75),ab=.35)),(18.8,.5,dict(mira=(-.2,-.5))),(19.6,.3,dict(mira=(.25,-.85),ab=.12)))
    anim_cara(S["rus"],RUSP,("L001","L002","L004"),(2.55,5.2),grito=1.1);anim_cara(S["chn"],CHNP,("L009",),(3.2,20.95),grito=1.35)
    Rf=dirs(98,61)*10.15
    if k==0:
        g=S["rus"].ojos[1].parent.matrix_world if 0 else None;bpy.context.view_layer.update();ojo=np.array(S["rus"].ojos[0].parent.matrix_world.translation);e,no,z=base(98,63.5)
        anim_cam(lambda t:dict(p=ojo+z*(2.15-.28*suave(t/1.3))-no*(1.55)+e*(-.55+.25*t),a=ojo+z*.12+e*.10,up=no,l=50,df=2.1,fs=.9))
    if k==1:
        def c(t):u=suave((t-T0-.0)/3.0)*.94+.06*(t-T0)/2.8;return dict(p=slerp(dirs(97,40),dirs(88,34),u)*(15.2+9.6*u),a=slerp(dirs(98,60),dirs(88,57),u)*(10.1-2.6*u),l=35,rol=math.radians(-3+3*u))
        anim_cam(c)
    ini2=lambda u:(slerp(dirs(93,41),dirs(97,43),u)*(17.4-1.5*u),Rf)
    if k==2:
        def c(t):
            u=(t-T0)/5.67;p,a=ini2(u);z=suave((t-7.1)/.35)*.9;p=p+(a-p)/np.linalg.norm(a-p)*z;h=.004*(1 if t<7.1 else 2);return dict(p=p+np.array([ruido(t,1),ruido(t,2),ruido(t,3)])*h*4,a=a,l=38)
        anim_cam(c)
    if k==3:
        lx=dirs(6.12,49.75);p0,a0=ini2(1.);p0=p0+(a0-p0)/np.linalg.norm(a0-p0)*.9;d0=p0/np.linalg.norm(p0);r0=np.linalg.norm(p0)
        def c(t):
            u=min(1,max(0,(t-T0-.12)/1.72));v=u**1.9*(1-.0*u);g=suave(min(1,u*1.12));alt=math.exp(math.log(r0-10)*(1-v)+math.log(.43)*v);d=slerp(d0,slerp(lx,dirs(8,47.5),.5),g);n=slerp(a0/np.linalg.norm(a0),lx,suave(min(1,u*1.5)));return dict(p=d*(10+alt),a=n*10.05,l=38-12*g,rol=math.radians(-16*math.sin(math.pi*g)),up=(0,0,1))
        anim_cam(c)
    if k==7:
        # despegue de Kazajistán
        kz=S["Kazakhstan"];kz.rotation_mode="QUATERNION";n=dirs(67,48);C=Vector(n*10.1);e,no,_=base(67,48);t0=18.22;ax=Vector(e*.8+no*.45+n*.15).normalized();lad=Vector(no*-.25+e*.12)
        for f in FR:
            t=tm(f);u=max(0,t-t0);h=8.5*u**2.0+.0;tr=.012*(1 if T0<t<t0 else 0);q=Quaternion(ax,u*u*3.4+u*1.1);p=C+Vector(n)*h+lad*h*.55+Vector(rn.normal(0,1,3)*tr);kz.rotation_quaternion=q;kz.location=p-q@C;key(kz,f,"location","rotation_quaternion")
        ro=rocas(110,.085,bpy.data.materials["roca"]);D=paises();pl=max(plano(D["Kazakhstan"],(67,48),.002),key=lambda g:g.area);R0=[]
        for i in range(len(ro)):q=pl.exterior.interpolate(rn.random(),normalized=True);m=rn.uniform(.55,1.02);R0.append((inv(np.array([[q.x*m,q.y*m]]),(67,48))[0],np.array([q.x,q.y])/math.hypot(q.x,q.y),rn.uniform(1.2,4.6),rn.uniform(.3,1.7),rn.normal(0,1,3)))
        for o,(b,w,vz,vr,gi) in zip(ro,R0):
            for f in FR:
                u=max(0,tm(f)-t0);h=vz*u-2.1*u*u;q=b*(10.12+max(-.05,h))+(e*w[0]+no*w[1])*vr*min(u,vz/2.1+.1);o.location=q;o.rotation_euler=gi*u*4;s=1 if u>0 and h>-.04 else 0.001;o.scale=(s,s,s);key(o,f,"location","rotation_euler","scale")
        mh=m_humo()
        for i in range(30):
            a=i/30+rn.uniform(0,.01);q=pl.exterior.interpolate(a,normalized=True);w=np.array([q.x,q.y])/math.hypot(q.x,q.y);b=inv(np.array([[q.x*.93,q.y*.93]]),(67,48))[0];P,F=_uvs(1,24,14);o=obj(f"humo{i}",mesh("humo",P,F),mh);o.rotation_euler=rn.uniform(0,6,3);v=rn.uniform(.7,1.5);su=rn.uniform(.2,.9);o.visible_shadow=False
            for f in FR:u=max(0,tm(f)-t0-.02);g=1-math.exp(-u*2.6);o.location=b*(10.14+.55*su*g)+(e*w[0]+no*w[1])*v*g*.85;s=.001 if u<=0 or f>=466 else .22+.74*g*(.6+su*.6);o.scale=(s,s,s*.8);alfa(o,f,.0 if u<=0 else .75*math.exp(-u*1.25));key(o,f,"location","scale")
        def c(t):
            u=(t-T0)/3.;j=.10*math.exp(-max(0,t-t0)*3.2)*(t>t0);s=np.array([ruido(t,q,9) for q in(1,2,3)])*j;w=suave((t-19.15)/.5);return dict(p=slerp(dirs(74,33),dirs(88,31),u)*(23.0-1.0*u-1.9*w)+s,a=slerp(dirs(76,53),dirs(93,41.5),w)*(9.2+.0*u)+s*.6,l=34+6*w,rol=math.radians(2*(1-u)))
        anim_cam(c)
    if k==12:
        S["fill"].data.energy=.03;v=slerp(np.array(S["sol"].rotation_quaternion@Vector((0,0,1))),dirs(150,12),1.0);cd=dirs(152,14);up=np.array([0,0,1.]);z=cd;x=np.cross(up,z);x/=np.linalg.norm(x);y=np.cross(z,x)
        f1=bpy.data.fonts.load("/usr/share/fonts/truetype/montserrat.otf") if False else bpy.data.fonts.load(B+"fl/titulo.otf");mt=m_liso("oro",(.98,.56,.17),.24,.3,1.);mb=m_liso("porcelana",(.92,.90,.86),.25,1.,emi=(1,.96,.9),emif=.28)
        M=Matrix((x,y,z)).transposed().to_quaternion();cen=cd*21.5
        def txt(s,tam,dy,mat,ext,esp):
            c=bpy.data.curves.new(s,"FONT");c.body=s;c.font=f1;c.size=tam;c.extrude=ext;c.bevel_depth=tam*.022;c.bevel_resolution=4;c.align_x="CENTER";c.align_y="CENTER";c.space_character=esp;c.materials.append(mat);o=bpy.data.objects.new(s,c);SC.collection.objects.link(o);o.rotation_mode="QUATERNION";o.rotation_quaternion=M;return o
        a1=txt("SOLO PUEDE QUEDAR",.70,0,mb,.05,1.22);a2=txt("UNO",2.5,0,mt,.22,1.08)
        for f in FR:
            t=tm(f)-T0;g=suave(t/.55);a1.location=cen+y*1.42+z*(-1.2*(1-g));a1.scale=(.001 if t<.0 else 1,)*3;g2=min(1,max(0,(t-.62)/.16));a2.location=cen-y*.42+z*(3.2*(1-g2)**2);q=.001 if t<.62 else 1;a2.scale=(q,q,q);key(a1,f,"location","scale");key(a2,f,"location","scale")
        foco("t1",tuple(cen-x*7+y*3+z*3),tuple(cen),1500,(1.,.80,.55),3);foco("t2",tuple(cen+x*7+y*2+z*4),tuple(cen),700,(.45,.62,1.),4);foco("t4",tuple(cen+z*6.5+y*3.5-x*2),tuple(cen),800,(1.,.88,.70),2.2);foco("t3",tuple(cen+y*6+z*1),tuple(cen),700,(1.,.95,.9),3)
        def c(t):
            u=(t-T0)/2.33;j=.05*math.exp(-max(0,t-T0-.78)*7)*(t>T0+.78);return dict(p=cd*(29.2+.9*u)+x*(-.25+.5*u)+np.array([ruido(t,q,9) for q in(1,2,3)])*j,a=cen*.99,l=35)
        anim_cam(c)
else:
    TT=S["tit"];Lx=S["L"];lux=S["lux"];dia=S["dia"];rus=TT["ru"]
    def esconde(q):q["o"].location=(0,900,0)
    luz=sol("sol",(-.80,.42,.26),9.,(1.,.58,.30),.9);cR=foco("claveR",(16,3,13),(-3,21,7),6500,(1.,.80,.62),4);cL=foco("claveL",(3.2,-5.5,4.),(0,0,1),210,(1.,.88,.74),2.4);BR=[]
    dia.default_value=.105;XL=1.95
    for y,d,h in((15,.34,4.2),(32,.65,8.)):
        mm,e=m_bruma((.80,.40,.23),d,h);q=obj("bruma",mesh("b",[[-120,0,-6],[120,0,-6],[120,0,h],[-120,0,h]],[[0,1,2,3]],suave=False),mm);q.location=(0,y,-2.2);q.visible_shadow=False;q.visible_diffuse=False;q.visible_glossy=False;e.default_value=.62;BR.append((e,q))
    Lx.location=(XL,0,.19);Lx.rotation_euler=(math.radians(-5),0,math.radians(-12));S["boton"].location=(0,0,-40)
    LUXP=Pista((0,0,dict(cierra=.05,mira=(-.42,.55),ceja=.6,son=-.15,enfado=0,asim=0,sube=0)),(12.9,.2,dict(cierra=.30,ceja=.1)),(13.9,.25,dict(enfado=.5,son=-.5,cierra=.28)),(14.6,.1,dict(enfado=.75,cierra=.02,ceja=.35,mira=(-.1,.28),son=-.1)),(15.95,.2,dict(enfado=.3,son=.35,cierra=.34,mira=(0,.03),ceja=.15,asim=.25)),(17.15,.12,dict(mira=(-.75,-.35),cierra=.1,ceja=.5)),(17.8,.05,dict(cierra=.75,son=.8)),(20.9,.0,dict(cierra=.42,sube=.2,son=.7,enfado=.28,mira=(0,0),asim=.2,ceja=.15)),(22.9,.2,dict(cierra=.5)),(26.7,.0,dict(cierra=.40,sube=.25,son=.75,enfado=.2,asim=.45,ceja=.4,mira=(0,.02))))
    for a,q in TT.items():
        if a!="ru" or k not in(4,5,6):
            if k not in(9,10):esconde(q)
    if k in(4,5,6):
        q=rus["o"];rus["c"].g.scale=(1,1,1)
        for f in FR:
            t=tm(f);u=suave((t-11.7)/1.5);b=boca(("L006",),t) or dict(ab=0);q.location=(-rus["centro"][0]-3.4,20.5,7.0-rus["centro"][1]-2.4*(1-u)+.10*b["ab"]);q.rotation_euler=(math.radians(4+7*u),0,math.radians(1.2*ruido(t,3)));key(q,f,"location","rotation_euler")
        anim_cara(rus["c"],Pista((0,0,dict(cierra=.30,mira=(.24,-.62),ceja=.25,enfado=.1,son=.55,asim=.1)),(12.7,.3,dict(asim=.35,ceja=.5,cierra=.2)),(14.5,.2,dict(son=.95,cierra=.35,ceja=.2)),(16.9,.3,dict(son=0,cierra=.1,ceja=.6,mira=(.0,-.72)))),("L006",),(13.3,15.6),grito=1.05)
    def salta(t):
        """L007: bota al gritar. L008: brinco hasta el botón"""
        z=0;sq=0;x,y=XL,0.;g=0
        if 14.6<t<16:z=.16*abs(math.sin((t-14.62)*math.pi/.33))*math.exp(-max(0,t-15.6)*4);sq=.05*math.cos((t-14.62)*2*math.pi/.33)
        if t>17.02:
            a=min(1,max(0,(t-17.02)/.20));u=min(1,max(0,(t-17.22)/.60));sq=-.20*math.sin(math.pi*a) if u==0 else .16*math.sin(math.pi*u)*(1-u) if u<1 else -.24*math.exp(-(t-17.82)*9)*math.cos((t-17.82)*28);x=XL+(-.45-XL)*u;y=-.35*u;z=2.0*4*u*(1-u)*(.78 if u<.5 else .78)+(.34*u if u<1 else .16);g=-2*math.pi*suave(u)
        return x,y,z,sq,g
    if k in(4,5,6):
        for f in FR:
            t=tm(f);x,y,z,sq,g=salta(t);Lx.location=(x,y,.19+z);Lx.scale=(1-sq*.6,1-sq*.6,1+sq);Lx.rotation_euler=(math.radians(-5+(2 if k==4 else 0)*ruido(t,5)),0,math.radians(-12)*(1-suave((t-17.2)/.5))+g);key(Lx,f,"location","scale","rotation_euler")
        anim_cara(lux,LUXP,("L007","L008"),(12.6,16.9),grito=1.35 if k==5 else 1.1)
    if k==6:
        for f in FR:
            t=tm(f);u=suave((t-16.35)/.45);S["boton"].location=(-.45,-.35,-.75+.95*u);p=suave((t-17.80)/.05);S["tecla"].location=(0,0,-.20*p);key(S["boton"],f,"location");key(S["tecla"],f,"location")
    if k==4:anim_cam(lambda t:dict(p=(1.15-.55*(t-T0)/2.9,-6.3+.35*(t-T0)/2.9,1.05+.05*ruido(t,1)),a=(-.35,6,3.65+.35*suave((t-T0)/1.4)),l=24,df=6.4,fs=5.6))
    if k==5:anim_cam(lambda t:dict(p=(XL-.35+.03*ruido(t,4,3),-3.7+.55*(t-T0)/1.4,1.15),a=(XL-.03,0,1.18+.02*ruido(t,2,5)),l=42,df=3.35-.4*(t-T0)/1.4,fs=1.8,rol=math.radians(-3)))
    if k==6:
        def c(t):j=.14*math.exp(-max(0,t-17.82)*8)*(t>17.82);w=suave((t-16.9)/.8);return dict(p=(.8-.7*w,-6.0+.5*w,1.25+j*ruido(t,1,9)),a=(.8-.95*w,0,1.12+.25*math.sin(math.pi*min(1,max(0,(t-17.2)/.6)))+j*ruido(t,2,9)),l=30,df=5.9,fs=2.8)
        anim_cam(c)
    noche=k in(8,9,10,11)
    if noche:
        vent=S["ventanas"];vent.default_value=5.
        for e,q in BR:e.default_value=.02
        if k==8:
            for f in FR:
                t=tm(f)-T0;a=1-suave((t-.10)/.16);dia.default_value=.105*a+.004;dia.keyframe_insert("default_value",frame=f)
                for l,v in((luz,9.),(cR,0),(cL,210)):l.data.energy=v*a;l.data.keyframe_insert("energy",frame=f)
        else:dia.default_value=.004;luz.data.energy=0;cR.data.energy=0;cL.data.energy=0
        luna=sol("luna",(.5,-.35,.7),.10,(.42,.58,1.),2)
    mz=m_haz()
    def cenital(x,y,z,alto,rad,W,t_on,haz=.5,suelo=0.,gig=None):
        s=foco("sp",(x,y-1.0,z+alto),(x,y,z),W,(1.,.86,.66),.25,2*math.degrees(math.atan(rad/alto)),.25);n=48;a=np.linspace(0,2*np.pi,n,endpoint=False);V=np.concatenate([np.stack([np.cos(a)*.18,np.sin(a)*.18-1.0,np.full(n,alto)],-1),np.stack([np.cos(a)*rad,np.sin(a)*rad,np.full(n,suelo-.4)],-1)]);h=obj("haz",mesh("haz",V,np.stack([np.arange(n),(np.arange(n)+1)%n,(np.arange(n)+1)%n+n,np.arange(n)+n],-1)),mz);h.location=(x,y,z);h.visible_shadow=False;h.visible_diffuse=False;h.visible_glossy=False
        if gig:gx,gy,gz,gh=gig;fr=foco("fr",(gx*.62+1.5,gy-gh*1.5-1,gz+gh*1.25),(gx,gy,gz+gh*.5),1.,(1.,.86,.68),.5,70,.6);Wf=17*(gh*1.75+1)**2
        for f in FR:
            t=tm(f);on=0. if t<t_on else 1+1.2*math.exp(-(t-t_on)*16)
            if gig:fr.data.energy=Wf*on;fr.data.keyframe_insert("energy",frame=f)
            s.data.energy=W*on;s.data.keyframe_insert("energy",frame=f);alfa(h,f,haz*on)
    if k==8:
        Lx.location=(0,0,.19);Lx.rotation_euler=(math.radians(-5),0,0);anim_cara(lux,LUXP,("L010",),(22.95,),grito=1.05);cenital(0,0,0,9,1.5,2200,21.32,.10);fr=foco("frL",(1.6,-4.2,2.6),(0,0,1.),1,(1.,.86,.68),.6)
        for f in FR:fr.data.energy=0 if tm(f)<21.32 else 95;fr.data.keyframe_insert("energy",frame=f)
        foco("relleno",(-3.2,-3.,1.2),(0,0,1),14,(.45,.6,1.),2)
        anim_cam(lambda t:dict(p=(-.55+.22*(t-T0),-4.6+.42*(t-T0),1.0),a=(0,0,1.17),l=45,df=4.4-.4*(t-T0),fs=1.8))
    if k in(9,10):
        CX,CY=1.15,-5.4
        F=[("ru",-1,39,31,16,-2.2),("ca",-26.5,34,15,13,-3.2),("us",27,34,16.5,11.5,-3.),("cn",-20.5,24,9.6,8,-4.9),("br",41,23,8.6,9,-5.),("in",-34,20,6.8,7.4,-3.6),("au",16.5,23.5,8.4,6.8,-4.8),("ar",33,20,4.8,8,-3.5),("dz",-3.6,22,4.9,4.9,-4.6),("kz",7.5,9.2,3.,3.,-.1)];F=[(a,CX+d*math.sin(math.radians(q)),CY+d*math.cos(math.radians(q)),w,h,z) for a,q,d,w,h,z in F];KX,KY=F[-1][1:3];ON={}
        for i,(a,x,y,w,h,z) in enumerate(F):
            t_on=23.42+.20*i;ON[a]=t_on;cenital(x,y-.6,z,46 if a!="kz" else 15,max(w*.46,2.0) if a!="kz" else 1.35,9000 if a!="kz" else 24000,t_on if k==9 else 0,.03 if a!="kz" else .11,0,(x,y,z,h) if a!="kz" else None)
            if a=="kz":continue
            q=TT[a];b=q["b"];s=min(w/(b[2]-b[0]),h/(b[3]-b[1]));q["o"].scale=(s,s,s);yaw=math.atan2(-(x-0),y)*.75;off=Vector((-(b[0]+b[2])/2*s,0,-b[1]*s+.05));off.rotate(Matrix.Rotation(yaw,3,"Z"));q["o"].rotation_euler=(math.radians(3),0,yaw);q["o"].location=Vector((x,y,z))+off
            g0=0 if k==9 else 1;hx,hy=KX-x,-(y-KY);d=math.hypot(hx,hy);mirh=(max(-.95,min(.95,hx*.11)),-.42)
            K=[(0,0,dict(cierra=1.,ceja=-.1,son=-.2,mira=(0,-.3)))]+[(t_on+.10,.14,dict(cierra=.0,ceja=.8)),(t_on+.5,.2,dict(cierra=.14,ceja=.2,mira=(-x*.02,-.42)))]+([(26.1+.03*i,.16,dict(mira=mirh,ceja=.75,cierra=.02,son=-.55))] if k==10 else [])
            anim_cara(q["c"],Pista(*K))
        Lx.location=(0.0,0,.19);Lx.rotation_euler=(math.radians(-5),0,math.radians(180));cenital(0,0,0,12,1.3,2600,0,.06);foco('contra',(-3.5,-4.5,3.2),(0,0,1.1),130,(.62,.74,1.),1.)
        if k==9:anim_cam(lambda t:dict(p=(CX+.15-.2*(t-T0),-5.0-.45*(t-T0),1.2+.6*suave((t-T0)/2.8)),a=(1.0,12,2.7+.2*(t-T0)/2.8),l=25,df=24,fs=11))
        else:anim_cam(lambda t:dict(p=(1.5,-2.4+.8*(t-T0),1.7),a=(KX+.2,KY,.95),l=29,df=6.4,fs=4.))
    if k==11:
        Lx.location=(0,0,.19);Lx.rotation_euler=(math.radians(-5),0,0);anim_cara(lux,LUXP,("L012",),(),grito=1.);cenital(0,0,0,9,1.5,2200,0,.10);foco("frL",(1.6,-4.2,2.6),(0,0,1.),95,(1.,.86,.68),.6);foco("relleno",(-3.2,-3.,1.2),(0,0,1),14,(.45,.6,1.),2);anim_cam(lambda t:dict(p=(.25,-3.35+.25*(t-T0),1.12),a=(0,0,1.18),l=50,df=3.15,fs=1.6))
for o in list(bpy.data.objects)+list(bpy.data.lights)+list(bpy.data.cameras):
    pass
motor(int(1920*ESC),int(1080*ESC),SPP,True,.0 if DEC=="A" else (-.1 if k<7 else .25))
print("listo",k,round(time.process_time()),flush=True)
for f in range(fa,fb,PASO):
    t=time.time();SC.frame_set(f)
    for c,est in BOCAS:c.pon_boca(est(tm(f)))
    SC.render.filepath=f"{out}/{f:04d}.png";bpy.ops.render.render(write_still=True);print("F",f,round(time.time()-t,1),flush=True)
