"""Decorados de la estación espacial, la Antártida y el cohete: python sets2.py out W spp puente|pasillo|reactor|esclusa|esclusa_ab|bodega|hielo|rampa|despegue|control|cabina|meteoro"""
from sets import *;from cine import _uvs
def m_panel(n="panel",c=(.62,.65,.70),rug=.38,met=.0):
    m=bpy.data.materials.new(n);t=N(m);a=t.ruido(1.2,6);b=t.ruido(26.,3);t.bsdf(base=t.mix(a.outputs[0],tuple(q*.72 for q in c),tuple(q*1.12 for q in c)),met=met,rug=rug,nor=t.bump(b.outputs[0],.05,.006));return m
def m_foto(n,f,k=1.):
    m=bpy.data.materials.new(n);t=N(m);x=t.tex(f,"uv",ext="EXTEND");e=t.n("ShaderNodeEmission");t.l(x.outputs[0],e.inputs[0]);e.inputs[1].default_value=k;o=t.n("ShaderNodeOutputMaterial");t.l(e.outputs[0],o.inputs[0]);return m
def lamina_(x0,x1,z0,z1,y,mt):return obj("foto",mesh("foto",[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],{"uv":[(0,0),(1,0),(1,1),(0,1)]},suave=False),mt)
def tubo(P,r,mt,cicl=False):
    cu=bpy.data.curves.new("t","CURVE");cu.dimensions="3D";cu.bevel_depth=r;cu.bevel_resolution=6;sp=cu.splines.new("POLY");sp.points.add(len(P)-1);sp.use_cyclic_u=cicl
    for q,p in zip(sp.points,P):q.co=(*p,1)
    o=bpy.data.objects.new("t",cu);bpy.context.scene.collection.objects.link(o);cu.materials.append(mt);return o
def aro(x,y,z,R,r,mt,n=96,eje="y"):
    A=np.linspace(0,2*np.pi,n,endpoint=False);P=[(x+math.cos(a)*R,y,z+math.sin(a)*R) if eje=="y" else (x+math.cos(a)*R,y+math.sin(a)*R,z) for a in A];return tubo(P,r,mt,True)
def suelo_(w,l,y,mt,z=0):return caja("suelo",0,y,z-.25,w,l,.5,mt,0)
def nave(W=17.,H=7.6,L=20.,fondo=True):
    bl=m_panel("panel",(.30,.335,.40));gr=m_panel("gris",(.13,.145,.18),.30,.4);su=m_panel("suelo",(.13,.14,.17),.14);lu=emi("tira",(.45,.80,1.),7.);bc=emi("blanca",(.92,.97,1.),10.)
    suelo_(W,L+10,L/2-5,su);caja("t",0,L/2-5,H+.25,W,L+10,.5,gr,0)
    for k in(-1,1):
        caja("p",k*(W/2+.2),L/2-5,H/2,.4,L+10,H,gr,0)
        for y in np.arange(-4,L,3.1):
            caja("pan",k*(W/2-.12),y,1.55,.35,2.85,2.3,bl,.10);caja("pan",k*(W/2-.12),y,4.35,.35,2.85,2.7,bl,.10);caja("pan2",k*(W/2-.45),y,6.75,1.,2.85,1.5,bl,.12,(0,k*.5,0));caja("lz",k*(W/2-.28),y,2.86,.08,2.7,.10,lu,.02)
    for y in np.arange(-3,L-1,4.2):caja("tub",0,y,H-.05,6.5,.5,.12,bc,.04);area((0,y,H-.25),(0,y,0),150,(.80,.90,1.),6.5,.8)
    for x in(-W*.28,W*.28):caja("guia",x,L/2-5,.012,.09,L+10,.03,lu,0)
    return bl,gr,su,lu,bc
def consola(x,y,a,bl,gr,pant):
    caja("c1",x,y,.55,2.6,1.1,1.1,bl,.12,(0,0,a));caja("c2",x,y-.1,1.25,2.6,1.1,.18,gr,.05,(-.42,0,a));caja("c3",x,y-.18,1.40,2.2,.75,.05,pant,.02,(-.42,0,a))
def roca_(R,mt,sem=3,n=5):
    import bmesh
    from mathutils import noise
    m=bpy.data.meshes.new("roca");b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=7,radius=1)
    for v in b.verts:
        p=v.co.normalized();h=1+.30*noise.fractal(p*1.3+Vector((sem,0,0)),1.,2.,4)+.07*noise.fractal(p*5+Vector((0,sem,0)),1.,2.1,5)
        for k in range(12):
            q=Vector((math.sin(k*7.1+sem),math.cos(k*3.7+sem),math.sin(k*5.3+1))).normalized();d=(p-q).length;rr=.18+.20*abs(math.sin(k*2.3));
            if d<rr:h-=.11*(1-(d/rr)**2)
            elif d<rr*1.25:h+=.035*(1-abs(d-rr*1.12)/(rr*.13))*(1 if abs(d-rr*1.12)<rr*.13 else 0)
        v.co=p*h*R
    b.to_mesh(m);b.free();m.polygons.foreach_set("use_smooth",[True]*len(m.polygons));return obj("roca",m,mt)
def m_meteoro(calor=1.):
    m=bpy.data.materials.new("met");t=N(m);a=t.ruido(1.6,9,rough=.65);b=t.ruido(5.,8,rough=.7);v=t.n("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE");v.inputs["Scale"].default_value=.55;tc=t.n("ShaderNodeTexCoord");ad=t.n("ShaderNodeVectorMath",operation="ADD");t.l(tc.outputs["Object"],ad.inputs[0]);t.l(b.outputs[1] if len(b.outputs)>1 else b.outputs[0],ad.inputs[1]);t.l(ad.outputs[0],v.inputs["Vector"]);r=t.n("ShaderNodeMapRange");r.inputs[1].default_value=0;r.inputs[2].default_value=.030;r.inputs[3].default_value=1;r.inputs[4].default_value=0;t.l(v.outputs["Distance"],r.inputs[0]);bs=t.bsdf(base=t.mix(a.outputs[0],(.028,.020,.016),(.17,.12,.09)),rug=.85,nor=t.bump(b.outputs[0],.8,.12,t.bump(a.outputs[0],.6,.3)));bs.inputs["Emission Color"].default_value=(1.,.07,.0,1);t.l(t.mat("MULTIPLY",t.mat("POWER",r.outputs[0],1.6),4.*calor),bs.inputs["Emission Strength"]);return m
def cohete(x,y,z,s=1.):
    bl=m_panel("coh",(.86,.88,.90),.25);ro=m_liso("rojo",(.62,.03,.03),.3,.4);ne=m_metal("tob",(.10,.10,.12),.35);R=vacio("coh");L=[]
    def g(o):o.parent=R;L.append(o);return o
    n=48;Z=np.array([0,.4,1.2,9,11,12.6,13.8,14.6,15.0]);Q=np.array([1.15,1.25,1.3,1.3,1.22,.98,.62,.28,.02]);A=np.linspace(0,2*np.pi,n,endpoint=False);V=np.concatenate([np.stack([np.cos(A)*q,np.sin(A)*q,np.full(n,h)],-1) for q,h in zip(np.interp(np.linspace(0,15,70),Z,Q),np.linspace(0,15,70))]);i=np.arange(n);F=np.concatenate([np.stack([j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i],-1) for j in range(69)]);g(obj("cu",mesh("cu",V,F),bl))
    for h,al in((2.2,.5),(8.6,1.1),(10.2,.25)):g(cil("fr",1.315,al,ro,(0,0,h),bis=.01))
    for a in(0,math.pi/2,math.pi,3*math.pi/2):
        a+=.6;o=g(obj("al",mesh("al",[(1.2,-.08,.0),(2.9,-.05,-1.0),(2.9,-.05,.7),(1.2,-.08,3.4),(1.2,.08,.0),(2.9,.05,-1.0),(2.9,.05,.7),(1.2,.08,3.4)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],suave=False),ro));o.rotation_euler=(0,0,a)
    v=m_liso("vid",(.01,.03,.06),.05,1.)
    for h in(12.0,7.2,5.6):g(cil("vm",.36 if h>11 else .28,.12,ne,(0,-1.02 if h>11 else -1.28,h),(math.pi/2,0,0)));g(cil("vv",.27 if h>11 else .20,.16,v,(0,-1.04 if h>11 else -1.30,h),(math.pi/2,0,0)))
    g(cil("tob",.85,.9,ne,(0,0,-.35)));R.location=(x,y,z);R.scale=(s,s,s);return R
def hace(n,out,W,spp):
    limpia();motor(W,W*9//16,spp,False,.35,"AgX - Medium High Contrast");c_=bpy.context.scene.cycles;c_.max_bounces=8;c_.diffuse_bounces=4;cielo((.004,.007,.018),1.,True);rng=np.random.default_rng(5);cm=camara("cam",26);bpy.context.scene.camera=cm;S=bpy.context.scene
    if n in("puente","votos"):
        bl,gr,su,lu,bc=nave(18.,7.8,15.);lamina_(-14,14,-3.6,12.2,19.,m_foto("tierra","tex/tierra_g3.jpg",1.5));pn=emi("pant",(.15,.62,1.),3.)
        caja("bajo",0,14.8,.75,18,.7,1.5,bl,.10);caja("alto",0,14.8,7.35,18,.7,1.1,bl,.10)
        for x in(-9,-4.5,4.5,9):caja("mont",x,14.7,4.2,.45,.6,6.4,gr,.08)
        for x in(-6.75,0,6.75):caja("lz",x,14.42,1.42,3.9,.06,.10,lu,.02)
        for x,a in((-6.1,.35),(6.1,-.35),(-2.4,.1),(2.4,-.1)):consola(x,12.6 if abs(x)<4 else 11.2,a,bl,gr,pn)
        area((0,14,5),(0,4,1),420,(.45,.70,1.),12,5);mira(cm,(0,-4.6,2.9),(0,10,3.0))
    if n=="pasillo":
        bl,gr,su,lu,bc=nave(11.,7.,34.)
        for y in np.arange(2,33,6.2):
            for k in(-1,1):caja("mj",k*4.9,y,3.5,1.0,.55,7.,bl,.12)
            caja("md",0,y,6.7,10.5,.55,.9,bl,.12);tubo([(-4.35,y-.32,.1),(-4.35,y-.32,6.2),(4.35,y-.32,6.2),(4.35,y-.32,.1)],.05,emi("ar",(.45,.80,1.),9.))
        caja("fin",0,31,3.5,11,.4,7,gr,0);cil("esc",1.9,.3,bl,(0,30.6,3.),(math.pi/2,0,0),.08);cil("esc2",1.2,.35,emi("roj",(1.,.12,.06),3.),(0,30.5,3.),(math.pi/2,0,0),.05)
        for x in(-3.9,3.9):tubo([(x,-5,6.3),(x,31,6.3)],.16,gr);tubo([(x*.9,-5,6.55),(x*.9,31,6.55)],.09,m_metal("cob",(.72,.40,.18),.3))
        mira(cm,(0,-4.2,2.8),(0,12,2.8))
    if n=="reactor":
        bl,gr,su,lu,bc=nave(18.,8.,16.);caja("fd",0,16.2,4,18,.4,8.4,gr,0);nu=emi("nuc",(.12,.75,1.),20.);cil("nu",.85,7.6,nu,(0,11.5,4),bis=0);v=m_liso("vid",(.5,.8,1.),.05,1.)
        for z in(.5,2.0,3.5,5.0,6.5,7.6):aro(0,11.5,z,1.5,.20,bl,eje="z");aro(0,11.5,z+.32,1.35,.05,m_metal("cb",(.72,.40,.18),.3),eje="z")
        for a in np.linspace(0,2*np.pi,8,endpoint=False):tubo([(math.cos(a)*1.5,11.5+math.sin(a)*1.5,0),(math.cos(a)*1.5,11.5+math.sin(a)*1.5,8)],.09,gr)
        caja("ba",0,11.5,.2,5,5,.4,gr,.1)
        for k in(-1,1):
            cil("tan",1.3,5.2,bl,(k*6.4,13.2,2.9),bis=.3);aro(k*6.4,13.2,1.6,1.32,.09,gr,eje="z");aro(k*6.4,13.2,4.2,1.32,.09,gr,eje="z")
            for z in(1.2,3.4,5.9):tubo([(k*1.5,11.5,z),(k*3.4,11.5,z),(k*4.2,12.4,z),(k*5.4,13.,z)],.16,gr)
        for z in(1.5,4.,6.5):punto((0,9.4,z),420,(.20,.78,1.),.6)
        mira(cm,(0,-4.6,2.9),(0,10,3.1))
    if n in("esclusa","esclusa_ab"):
        bl,gr,su,lu,bc=nave(16.,7.8,14.);am=m_liso("ama",(.85,.52,.02),.45);ne=m_liso("neg",(.02,.02,.02),.5);y=14.;w=3.1;alt=6.
        for k in(-1,1):caja("mu",k*(w+2.6),y+.2,3.9,5.2,.8,7.8,bl,.05);caja("jb",k*(w+.2),y-.35,3.1,.5,.5,6.3,gr,.06)
        caja("mt",0,y+.2,alt+.95,2*w+.6,.8,1.9,bl,.05);caja("jt",0,y-.35,alt+.1,2*w+.9,.5,.5,gr,.06)
        for k in(-1,1):
            for i in range(10):caja("ry",k*(w+.75),y-.28,.35+i*.62,.55,.08,.31,am if i%2 else ne,.01)
        rj=emi("rj",(1.,.10,.04) if n=="esclusa_ab" else (.15,1.,.45),14.);caja("lz",0,y-.35,alt+.75,2.2,.2,.35,rj,.05)
        if n=="esclusa":
            for k in(-1,1):
                caja("h",k*w/2,y+.25,alt/2,w-.05,.5,alt,m_panel("hoja",(.46,.49,.55),.3,.5),.05)
                for z in(1.2,3.,4.8):caja("hp",k*w/2,y-.05,z,w-.7,.12,1.3,bl,.06)
            caja("ma",0,y-.12,3.0,.5,.3,1.6,am,.08)
        else:lamina_(-11,11,-3.2,9.2,24.,m_foto("tierra","tex/tierra_g3.jpg",1.6))
        mira(cm,(0,-4.6,2.9),(0,10,3.0))
    if n=="bodega":
        bl,gr,su,lu,bc=nave(18.,7.8,18.);caja("fd",0,18.2,4,18,.4,8.4,gr,0);C=[m_panel("k1",(.55,.33,.10),.5),m_panel("k2",(.10,.26,.42),.5),m_panel("k3",(.38,.40,.42),.5),m_panel("k4",(.42,.08,.06),.5)]
        for k in(-1,1):
            for j,y in enumerate((6.5,10.3,14.1)):
                z=0
                for i in range(3 if j else 2):h=1.7+.3*rng.random();caja("cj",k*(7.-.5*rng.random()),y,z+h/2,2.6,2.9,h,C[(i*2+j+(k>0))%4],.07,(0,0,rng.normal(0,.06)));z+=h
        for x in(-3.4,0,3.4):
            z=0
            for i in range(2 if x else 3):h=1.8;caja("cf",x+rng.normal(0,.15),15.8,z+h/2,2.9,2.4,h,C[(i+int(x)+4)%4],.07,(0,0,rng.normal(0,.05)));z+=h
        mira(cm,(0,-4.6,2.9),(0,10,2.7))
    if n=="hielo":
        cielo_real(1.2,-28,.12,1.6);sol("sol",(-.55,.80,.13),1.5,(1.,.52,.28),1.);sol("s2",(.5,-.6,.8),.30,(.45,.62,1.),8.);mt=bpy.data.materials.new("nieve");t=N(mt);a=t.ruido(.5,9,rough=.6);b=t.ruido(8.,6);t.bsdf(base=t.mix(a.outputs[0],(.62,.76,.90),(.93,.95,.97)),rug=.55,nor=t.bump(b.outputs[0],.35,.03,t.bump(a.outputs[0],.5,.16)))
        m=520;X,Y=np.meshgrid(np.linspace(-70,70,m),np.linspace(-9,150,m));r=lambda s,k:cv2.GaussianBlur(np.random.default_rng(k).normal(size=(m,m)).astype(np.float32),(0,0),s);R1=r(16,1);R1/=R1.std();R2=r(4,2);R2/=R2.std();d=np.clip((Y-14)/40,0,1);cr=np.clip((np.abs(X)-9)/22,0,1);Z=.10*R2*.6+.16*R1+d*cr*(2.4+1.9*np.abs(R1)+.5*R2)+np.clip((Y-70)/50,0,1)*(9+6*R1);i=np.arange(m*(m-1)).reshape(m-1,m)[:,:-1].ravel();obj("sn",mesh("sn",np.stack([X.ravel(),Y.ravel(),Z.ravel()],-1),np.stack([i,i+1,i+m+1,i+m],-1)),mt)
        hi=m_liso("hielo",(.42,.72,.90),.12,1.)
        for x,y,s,k in((-15,24,3.4,2),(17,30,4.6,5),(-26,46,6.,8),(9,58,5.,11)):o=roca_(s,hi,k);o.location=(x,y,s*.25);o.scale=(1,.8,1.25)
        S.view_settings.exposure=.15;mira(cm,(0,-7.2,3.1),(0,12,3.4))
    if n in("rampa","despegue","rampa_v"):
        cielo_real(3.2,-70,.13,3.);sol("sol",(-.9,.35,.13),2.3,(1.,.55,.28),1.);mt=bpy.data.materials.new("des");t=N(mt);a=t.ruido(.35,9);b=t.ruido(5.,7);t.bsdf(base=t.mix(a.outputs[0],(.16,.075,.035),(.40,.22,.12)),rug=.9,nor=t.bump(b.outputs[0],.5,.06))
        m=420;X,Y=np.meshgrid(np.linspace(-90,90,m),np.linspace(-10,190,m));r=cv2.GaussianBlur(np.random.default_rng(4).normal(size=(m,m)).astype(np.float32),(0,0),12);r/=r.std();r2=cv2.GaussianBlur(np.random.default_rng(6).normal(size=(m,m)).astype(np.float32),(0,0),2.5);r2/=r2.std();Z=-.08+.05*r2+np.clip((np.hypot(X*.8,Y-20)-38)/70,0,1)*(5+7*np.abs(r)+.6*r2);i=np.arange(m*(m-1)).reshape(m-1,m)[:,:-1].ravel();obj("ds",mesh("ds",np.stack([X.ravel(),Y.ravel(),Z.ravel()],-1),np.stack([i,i+1,i+m+1,i+m],-1)),mt)
        ho=m_horm("horm",(.30,.30,.31),.9,.6);caja("plat",0,12,.02,40,46,.12,ho,0);caja("base",0,24,.6,9,9,1.2,ho,.15);me=m_metal("to",(.45,.10,.06),.5);am=m_liso("ama",(.85,.52,.02),.45)
        for k in(-1,1):
            caja("ln",k*4.4,2,.09,.22,40,.02,am,0)
            for y in(4,12):tubo([(k*13,y,0),(k*13,y,7.5)],.10,ho);caja("fo",k*13,y-.2,7.6,1.5,.3,.7,emi("fc",(1.,.86,.62),40.),.04);foco("f",(k*12.6,y-.4,7.4),(0,20,5),2600,(1.,.84,.62),.4,52)
        tx=5.4
        for a in(-1.2,1.2):
            for b in(-1.2,1.2):tubo([(tx+a,24+b,0),(tx+a,24+b,21)],.10,me)
        for z in np.arange(0,21,2.1):
            tubo([(tx-1.2,22.8,z),(tx+1.2,22.8,z+2.1)],.06,me);tubo([(tx+1.2,22.8,z),(tx-1.2,22.8,z+2.1)],.06,me);tubo([(tx-1.2,22.8,z),(tx+1.2,22.8,z),(tx+1.2,25.2,z),(tx-1.2,25.2,z)],.07,me,True)
        for z in(8.,14.):
            if n=="rampa":caja("bz",3.3,24,z,3.,.5,.4,me,.04)
        if n=="rampa":cohete(0,24,1.9,1.18)
        if n=="despegue":
            cohete(0,24,7.2,1.18);fu=emi("fu",(1.,.62,.18),60.);
            o=cil("ll",.62,6.6,fu,(0,24,3.3));o.scale=(1,1,1);punto((0,23,3.2),26000,(1.,.55,.20),1.4)
            hu=m_humo((.80,.70,.62))
            for i in range(90):
                a=rng.random()*6.283;d=1.2+11*rng.random()**.8;s_=1.3+2.6*rng.random()*(.5+d/12);o=obj("h",mesh("h",*_uvs(1.,24,16)),hu);o.location=(math.cos(a)*d*1.5,24+math.sin(a)*d*.7,.7+s_*.45);o.scale=(s_*1.3,s_,s_*.85);o.color=(1,1,1,.85)
        mo=m_meteoro(1.3);o=roca_(8.2,mo,3);o.location=(-31,78,43);ll=emi("co",(1.,.42,.10),2.2)
        punto((-24,66,36),30000,(1.,.42,.12),3.);mira(cm,(0,-7.6,2.6),(0,16,6.6))
    if n=="control":
        bl,gr,su,lu,bc=nave(19.,8.,15.);caja("fd",0,15.2,4,19,.4,8.4,gr,0);caja("mar",0,14.85,4.6,11.6,.3,5.6,m_panel("mm",(.05,.055,.07),.3,.4),.12);lamina_(-5.5,5.5,2.1,7.1,14.66,emi("pan",(.015,.05,.09),1.))
        pn=emi("pant",(.15,.62,1.),3.);rj=emi("rj",(1.,.16,.06),4.)
        for k in(-1,1):
            for z in(2.6,4.7,6.6):caja("pl",k*7.75,14.8,z,2.9,.25,1.6,m_panel("mm2",(.05,.055,.07),.3,.4),.06);caja("pp",k*7.75,14.65,z,2.6,.05,1.3,pn if z>3 else rj,.02)
        for x,a in((-6.2,.35),(6.2,-.35),(-2.2,.08),(2.2,-.08)):consola(x,11.6 if abs(x)<4 else 10.4,a,bl,gr,pn)
        mira(cm,(0,-4.6,2.9),(0,10,3.1))
    if n=="cabina":
        bl,gr,su,lu,bc=nave(15.,7.2,11.);caja("fd",0,11.3,3.6,15,.5,7.4,bl,.05);te=m_liso("tela",(.42,.04,.03),.7);v=m_foto("tierra","tex/tierra_g3.jpg",1.5)
        for x in(-4.9,0,4.9):
            aro(x,11.,4.9,1.25,.22,gr);o=obj("vt",mesh("vt",[(x+math.cos(a)*1.2,10.98,4.9+math.sin(a)*1.2) for a in np.linspace(0,2*np.pi,64,endpoint=False)]+[(x,10.98,4.9)]*1,[(i,(i+1)%64,64) for i in range(64)],{"uv":[(.5+.16*(x/4.9)+math.cos(a)*.13,.5+math.sin(a)*.23) for a in np.linspace(0,2*np.pi,64,endpoint=False)]+[(.5+.16*(x/4.9),.5)]},suave=False),v)
        for i,x in enumerate(np.linspace(-5.4,5.4,5)):caja("as",x,8.2,.75,1.75,1.6,.45,te,.15);caja("re",x,8.95,2.0,1.75,.4,2.5,te,.16,(-.12,0,0));caja("ca",x,9.05,3.45,1.0,.38,.6,te,.14,(-.12,0,0));caja("pi",x,8.3,.28,.7,.9,.55,gr,.05)
        mira(cm,(0,-4.4,2.9),(0,9,2.7))
    if n=="meteoro":
        lamina_(-33,51,-21.5,25.7,40.,m_foto("tierra","tex/tierra_g3.jpg",1.1));o=roca_(4.6,m_meteoro(1.6),3);o.location=(-5.2,12,2.6);o.rotation_euler=(.4,.2,.5);sol("s",(-.7,-.5,.5),4.,(1.,.80,.62),1.);sol("s2",(.8,.4,-.2),1.1,(.35,.55,1.),1.);punto((-9,8,7),2200,(1.,.45,.15),2.);mira(cm,(0,-8,2),(0,10,2))
    S.render.image_settings.color_mode="RGB";S.render.filepath=f"{out}/{n}.png";bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv
    for n in a[4:]:t=time.time();hace(n,a[1],int(a[2]),int(a[3]));print("F set",n,round(time.time()-t),flush=True)
