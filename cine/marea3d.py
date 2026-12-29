"""Piezas del vídeo del mar que sube: alturas, agua, grifo, picos, abismo y dique. python marea3d.py fondo|agua|altura|globo|grifo|valvula|picos|abismo|dique ... """
from fondo import *;import globo as GL
def crudo(expo=0):v=bpy.context.scene.view_settings;v.view_transform="Raw";v.look="None";v.exposure=expo
def emite(n,val=None,uv=None):
    m=bpy.data.materials.new(n);t=N(m);e=t.n("ShaderNodeEmission")
    if uv:q=t.tex("tex/altura.png",uv,False,interp="Cubic");t.l(q.outputs[0],e.inputs[0])
    else:e.inputs[0].default_value=(val,val,val,1)
    o=t.n("ShaderNodeOutputMaterial");t.l(e.outputs[0],o.inputs[0]);return m
def pon(o,m):o.data.materials.clear();o.data.materials.append(m)
def mundo_plano(v):w=bpy.data.worlds.new("wp");bpy.context.scene.world=w;w.use_nodes=True;b=[n for n in w.node_tree.nodes if n.type=="BACKGROUND"][0];b.inputs[0].default_value=(v,v,v,1);b.inputs[1].default_value=1
def saca(n,modo="RGB"):s=bpy.context.scene;s.render.image_settings.color_mode=modo;s.render.film_transparent=modo=="RGBA";s.render.filepath=n;bpy.ops.render.render(write_still=True);print("F",n.split("/")[-1],flush=True)
def capa(tipo,id,out,W,spp):
    """agua: la misma vista sin tierra. altura: cuánto mide cada píxel (gris = (m/8849)^0,4), cielo = blanco"""
    if tipo=="agua":
        MP0=MP["mundo"];P0=PS[id]["rings"] if id in PS else None;MP["mundo"]={}
        try:monta(id,"dia",W,spp)
        finally:MP["mundo"]=MP0
        saca(f"{out}/w_{id}.png");return
    monta(id,"dia",W,8);s=bpy.context.scene;s.camera.data.dof.use_dof=False;s.cycles.use_denoising=False;crudo();mundo_plano(1.)
    for o in list(s.objects):
        if o.type=="MESH":
            n=o.name.split(".")[0]
            if n=="nube":o.hide_render=True
            elif n=="suelo":pon(o,emite("alt",uv="mundo"))
            elif n=="hoyo":pon(o,emite("hoyo",.03))
            else:pon(o,emite("mar0",0.))
        elif o.type=="LIGHT":o.hide_render=True
    saca(f"{out}/h_{id}.png")
VISTA={"am":((-70,-6),(-62,14)),"as":((92,24),(84,30)),"gr":((-75,8),(-70,20))}
def globo(v,tipo,out,W,spp):
    (lo,la),(sx,sy)=VISTA[v];b0=GL.base;GL.base=lambda a,b:b0(lo,la);s=xyz(np.array([sx+28.]),np.array([sy+12.]))[0];GL.monta_am(s/np.linalg.norm(s));GL.base=b0;S=bpy.context.scene;motor(W,W*9//16,spp,False,.75);bpy.data.objects["fill"].data.energy=.8;S.camera.data.lens=35;mira(S.camera,xyz(lo,la)*27.5,np.zeros(3)+np.array([0,0,-.1]))
    if v=='gr':d=np.ravel(xyz(np.array([float(lo)]),np.array([float(la)]))[0]);d=d/np.linalg.norm(d);u=np.array([0,0,1.])-d*d[2];u/=np.linalg.norm(u);q=math.radians(23.5);S.camera.data.lens=30;mira(S.camera,d*30,d*30+(-d*math.cos(q)+u*math.sin(q))*30)
    if tipo=="w":
        bpy.data.objects["resto"].hide_render=True;m=bpy.data.materials.new("marg");t=N(m);n=t.ruido(9.,5);n2=t.ruido(.5,4);t.bsdf(base=t.mix(n2.outputs[0],(.004,.045,.12),(.012,.11,.21)),rug=.28,ior=1.33,nor=t.bump(n.outputs[0],.12,.01));pon(bpy.data.objects["oceano"],m)
    if tipo=="h":
        S.cycles.use_denoising=False;crudo();mundo_plano(1.)
        for o in list(S.objects):
            if o.type=="LIGHT":o.hide_render=True
            elif o.type=="MESH":
                n=o.name.split(".")[0]
                if n=="resto":pon(o,emite("alt",uv="mundo"))
                elif n=="oceano":pon(o,emite("mar0",0.))
                else:o.hide_render=True
    saca(f"{out}/{tipo}_g_{v}.png")
def tubo(n,P,r,mat,cic=False):
    q=bpy.data.curves.new(n,"CURVE");q.dimensions="3D";q.bevel_depth=r;q.bevel_resolution=16;q.use_fill_caps=True;s=q.splines.new("NURBS");s.points.add(len(P)-1);s.use_endpoint_u=not cic;s.use_cyclic_u=cic;s.order_u=4;s.resolution_u=24
    for p,c in zip(s.points,P):p.co=(*c,1)
    o=bpy.data.objects.new(n,q);bpy.context.scene.collection.objects.link(o);q.materials.append(mat);return o
def giro(n,perf,mat,loc=(0,0,0),nu=96):
    """cuerpo de revolución: perf = [(r,z)...]"""
    P=np.array(perf,float);a=np.linspace(0,2*np.pi,nu,endpoint=False);V=np.stack([np.outer(P[:,0],np.cos(a)),np.outer(P[:,0],np.sin(a)),np.repeat(P[:,1:],nu,1)],-1).reshape(-1,3);F=[]
    for i in range(len(P)-1):
        for j in range(nu):k=(j+1)%nu;F.append((i*nu+j,i*nu+k,(i+1)*nu+k,(i+1)*nu+j))
    o=obj(n,mesh(n,V,np.array(F)),mat);o.location=loc;return o
def rueda(padre,mat,r=1.):
    a=np.linspace(0,2*np.pi,24,endpoint=False);w=tubo("aro",[(math.cos(q)*r*1.05,math.sin(q)*r*1.05,0) for q in a],r*.17,mat,True);w.parent=padre
    for k in range(4):q=k*math.pi/2+.4;w=tubo("radio",[(0,0,.08*r),(math.cos(q)*r*.5,math.sin(q)*r*.5,.05*r),(math.cos(q)*r,math.sin(q)*r,0)],r*.11,mat);w.parent=padre
    w=esfera("boton",r*.30,mat,48,24);w.parent=padre;w.scale=(1,1,.7)
def hace_grifo(E,cromo,rojo,agua):
    tubo("cano",[(9,0,2.2),(5.5,0,2.2),(3,0,2.2),(1.2,0,2.35),(.1,0,2.3),(0,0,1.2),(0,0,.45),(0,0,.2)],.62,cromo).parent=E
    giro("boca",[(.60,.55),(.74,.5),(.78,.2),(.78,-.12),(.70,-.2),(.56,-.2),(.54,.1),(.0,.12)],cromo).parent=E
    giro("cuello",[(.95,2.0),(1.0,2.4),(.86,2.9),(.5,3.05),(.42,3.7),(.3,3.75),(.0,3.75)],cromo,(3.2,0,0)).parent=E
    v=vacio("valv",E);v.location=(3.2,0,3.95);v.rotation_euler=(-.42,.10,.3);rueda(v,rojo,1.15)
    if agua:
        z=np.linspace(0,-16,160);rr=.50-.13*np.clip(-z/4,0,1)+.35*np.clip((-z-9)/6,0,1)**2;perf=[(float(a*(1+.05*math.sin(b*3.1)+.03*math.sin(b*7.7))),float(b)) for a,b in zip(rr,z)];giro("chorro",perf,agua).parent=E
def grifo(on,out,W,spp):
    """grifo y chorro sueltos, con transparencia: se montan sobre el planeta"""
    limpia();motor(100,100,spp,False,.1);luz();foco("r",(14,-8,10),(3,0,2),1600,(.75,.86,1.),7.);foco("b",(-10,-12,-4),(1,0,1),500,(1.,.9,.8),6.);E=vacio("grifo");ag=bpy.data.materials.new("chorro");t=N(ag);n=t.ruido(1.1,5);b=t.bump(n.outputs[0],.6,.14);t.bsdf(base=(.22,.58,.92),rug=.07,met=.15,coat=1.,nor=b)
    if on:
        z=np.linspace(0,-16,200);giro("chorro",[(float((.50-.10*np.clip(-q/4,0,1))*(1+.05*math.sin(q*3.1)+.03*math.sin(q*7.7))),float(q)) for q in z],ag).parent=E;cam(110,[-.8,-15.8,.8,0]);guarda(out+"/chorro.png")
    else:hace_grifo(E,m_liso("cromo",(.80,.82,.86),.13,0.,1.),m_liso("rojo",(.75,.01,.012),.22,1.),None);cam(150,[-1.6,-.6,10,5.6]);guarda(out+"/grifo.png")
    print("F grifo",on,flush=True)
def valvula(out):
    limpia();motor(100,100,64,False,.1);luz();v=vacio("v");v.rotation_euler=(1.05,.12,.2);rueda(v,m_liso("rojo",(.75,.01,.012),.20,1.),1.6);giro("vast",[(.0,-1.9),(.20,-1.9),(.24,-1.6),(.24,-.2),(.4,0)],m_liso("cromo",(.86,.88,.92),.14,0.,1.)).parent=v;cam(220,[-2.6,-2.6,2.6,2.6]);guarda(out+"/valvula.png");print("F valvula",flush=True)
ALT=[("DNK",171),("NLD",322),("URY",514),("PRY",842),("CUB",1974),("BRA",2995),("ESP",3715),("VEN",4978),("MEX",5636),("COL",5775),("ECU",6263),("BOL",6542),("PER",6768),("CHL",6893),("ARG",6961),("NPL",8849)]
def picos(out,W,spp):
    """todas las montañas a la misma escala vertical, de menor a mayor. ancho 24, suelo z=0, 8849 m = 8,2"""
    limpia();motor(W,W*9//16,spp,False,.15);cielo_real(34,-60,.25,1.2);sol("sol",(-.62,-.55,.58),4.6,(1.,.90,.76),1.5);rn=np.random.default_rng(5);n=260
    m=bpy.data.materials.new("roca");t=N(m);sx=t.n("ShaderNodeSeparateXYZ");t.l(t.n("ShaderNodeNewGeometry").outputs["Position"],sx.inputs[0]);ns=t.ruido(1.4,8,rough=.65);nm=t.n("ShaderNodeSeparateXYZ");t.l(t.n("ShaderNodeNewGeometry").outputs["Normal"],nm.inputs[0])
    z=t.mat("ADD",sx.outputs[2],t.mat("MULTIPLY",t.mat("SUBTRACT",ns.outputs[0],.5),2.2));R=t.n("ShaderNodeValToRGB");e=R.color_ramp.elements;e[0].position=.0;e[0].color=(.10,.20,.045,1);e[1].position=1;e[1].color=(.92,.94,.97,1)
    for p,c in((.22,(.16,.22,.06,1)),(.36,(.20,.15,.10,1)),(.52,(.17,.14,.125,1)),(.58,(.85,.88,.93,1))):q=e.new(p);q.color=c
    t.l(t.mat("DIVIDE",z,8.2),R.inputs[0]);n2=t.ruido(5.,8,rough=.7);b=t.bump(n2.outputs[0],.8,.09);t.bsdf(base=R.outputs[0],rug=.85,nor=b)
    k=len(ALT);X=[-11.1+22.2*(i+.5)/k for i in range(k)]
    def ruido2(x,y,s):
        o=0;a=1.
        for j in range(5):o=o+a*(1-np.abs(np.sin(x*1.3*2**j+s*1.7+j*2.1+.8*np.sin(y*1.1*2**j+s))));a*=.5
        return o/1.9
    for i,(id,alt) in enumerate(ALT):
        h=alt/8849*8.2;w=.80+.95*min(1,h/4)+.03*h;x=np.linspace(-1,1,n);A,Bb=np.meshgrid(x,x);d=np.hypot(A,Bb);an=np.arctan2(Bb,A);rug=ruido2(A*2.2+an*.7,Bb*2.2,i*3.3);cre=np.clip(1-d,0,1);H=h*(.55*cre+.45*cre**1.9)*(1-.55*(1-rug)*np.clip(d*1.5,0,1));H=H*h/max(H.max(),1e-6);V=np.stack([A*w+X[i],Bb*w*1.1+(.9*(i%3)),H],-1).reshape(-1,3);I=np.arange(n*(n-1)).reshape(n-1,n)[:,:-1].ravel();obj("pico",mesh("p"+id,V,np.stack([I,I+1,I+n+1,I+n],-1)),m)
    g=m_liso("llano",(.10,.17,.05),.9);o=obj("llano",mesh("llano",np.array([(-60,-14,.0),(60,-14,.0),(60,60,.0),(-60,60,.0)],float),np.array([(0,1,2,3)])),g)
    telon("dia");mr=[q for q in bpy.context.scene.world.node_tree.nodes if q.type=="MAP_RANGE"][-1];mr.inputs[1].default_value=-.05;mr.inputs[2].default_value=.5
    c=camara();bpy.context.scene.camera=c;c.data.type="ORTHO";c.data.ortho_scale=24;mira(c,(0,-40,5.2),(0,0,5.2));w=bpy.context.scene.world
    # el cielo en ortográfica sale plano: telón detrás con degradado
    tl=bpy.data.materials.new("tel");t=N(tl);s=t.n("ShaderNodeSeparateXYZ");t.l(t.n("ShaderNodeNewGeometry").outputs["Position"],s.inputs[0]);r=t.n("ShaderNodeMapRange");r.inputs[1].default_value=0;r.inputs[2].default_value=13;t.l(s.outputs[2],r.inputs[0]);e=t.n("ShaderNodeEmission");t.l(t.mix(r.outputs[0],(.72,.86,.98),(.10,.33,.80)),e.inputs[0]);o=t.n("ShaderNodeOutputMaterial");t.l(e.outputs[0],o.inputs[0]);obj("telon",mesh("telon",np.array([(-60,30,-5),(60,30,-5),(60,30,30),(-60,30,30)],float),np.array([(0,1,2,3)])),tl);saca(f"{out}/picos.png")
def abismo(out,W,spp):
    limpia();motor(W,W*9//16,spp,False,.3);cielo((.02,.10,.20),1.,False);sol("sol",(-.15,-.25,.95),2.6,(.55,.85,1.),6);rn=np.random.default_rng(8)
    def agua(m,t,base,nor,rug=.9):
        """color que se pierde en azul con la distancia"""
        bs=t.n("ShaderNodeBsdfPrincipled");bs.inputs["Roughness"].default_value=rug;t.l(base,bs.inputs["Base Color"]);t.l(nor,bs.inputs["Normal"]);cd=t.n("ShaderNodeCameraData");r=t.n("ShaderNodeMapRange");r.inputs[1].default_value=12;r.inputs[2].default_value=80;t.l(cd.outputs["View Distance"],r.inputs[0]);e=t.n("ShaderNodeEmission");e.inputs[0].default_value=(.012,.16,.30,1);x=t.n("ShaderNodeMixShader");t.l(t.mat("POWER",r.outputs[0],.55),x.inputs[0]);t.l(bs.outputs[0],x.inputs[1]);t.l(e.outputs[0],x.inputs[2]);o=t.n("ShaderNodeOutputMaterial");t.l(x.outputs[0],o.inputs[0])
    n=520;x=np.linspace(-70,70,n);y=np.linspace(-14,90,n);X,Y=np.meshgrid(x,y);Z=.55*np.sin(X*.21+.6*np.sin(Y*.13))+.4*np.sin(Y*.27+X*.08)+.05*np.sin(Y*3.1+1.6*np.sin(X*.5))+np.clip((Y-34)/30,0,1)**1.5*13*(.6+.4*np.sin(X*.16+1.2))
    m=bpy.data.materials.new("arena");t=N(m);a=t.ruido(.5,8);v=t.n("ShaderNodeTexVoronoi",feature="SMOOTH_F1");v.inputs["Scale"].default_value=.55;w=t.ruido(.5,3);co=t.n("ShaderNodeTexCoord").outputs["Object"];ad=t.n("ShaderNodeVectorMath",operation="ADD");t.l(co,ad.inputs[0]);t.l(w.outputs[1] if len(w.outputs)>1 else w.outputs[0],ad.inputs[1]);t.l(ad.outputs[0],v.inputs["Vector"]);cau=t.mat("POWER",v.outputs["Distance"],3.2);base=t.mix(a.outputs[0],(.42,.36,.24),(.70,.62,.44));base=t.mix(1.,base,t.mix(t.mat("MULTIPLY",cau,3.2,True),(.75,.8,.85),(2.6,3.,3.)),"MULTIPLY");agua(m,t,base,t.bump(a.outputs[0],.5,.2))
    I=np.arange(n*(n-1)).reshape(n-1,n)[:,:-1].ravel();obj("fondo",mesh("fondo",np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([I,I+1,I+n+1,I+n],-1)),m)
    def roca(col,n_):
        m=bpy.data.materials.new(n_);t=N(m);a=t.ruido(1.2,8);agua(m,t,t.mix(a.outputs[0],tuple(q*.45 for q in col),col),t.bump(a.outputs[0],1.,.4),.85);return m
    MR=[roca((.23,.20,.18),"r1"),roca((.75,.16,.20),"c1"),roca((.85,.42,.12),"c2"),roca((.42,.18,.55),"c3"),roca((.12,.42,.20),"c4")]
    for k in range(70):
        px=rn.uniform(-44,44);py=rn.uniform(-3,40);
        if abs(px)<9+py*.3 and py<9:continue
        s=rn.uniform(.5,2.6)*(1.6 if py>20 else 1);u=np.linspace(0,2*np.pi,48);v_=np.linspace(0,np.pi,24);U,Vv=np.meshgrid(u,v_);r=1+.22*np.sin(3*U+k)*np.sin(2*Vv+k)+.12*np.sin(7*U+2*k)*np.sin(5*Vv);P=np.stack([r*np.cos(U)*np.sin(Vv),r*np.sin(U)*np.sin(Vv),.75*r*np.cos(Vv)],-1).reshape(-1,3)*s+np.array([px,py,.2]);I=np.arange(48*23).reshape(23,48)[:,:-1].ravel();obj("roca",mesh("roca",P,np.stack([I,I+1,I+49,I+48],-1)),MR[0])
        for j in range(rn.integers(0,5)):
            cx,cy=px+rn.normal(0,s),py-s*.6+rn.normal(0,.6);mt=MR[int(rn.integers(1,5))]
            for q in range(6):a_=rn.uniform(-.5,.5);h=rn.uniform(.6,1.7);tubo("coral",[(cx,cy,-.2),(cx+a_*.4*h,cy,h*.5),(cx+a_*h,cy+rn.normal(0,.2),h)],.09+.05*rn.random(),mt)
    tl=bpy.data.materials.new("tel");t=N(tl);s=t.n("ShaderNodeSeparateXYZ");t.l(t.n("ShaderNodeNewGeometry").outputs["Position"],s.inputs[0]);r=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP");r.inputs[1].default_value=2;r.inputs[2].default_value=52;t.l(s.outputs[2],r.inputs[0]);e=t.n("ShaderNodeEmission");t.l(t.mix(r.outputs[0],(.012,.16,.30),(.10,.62,.85)),e.inputs[0]);o=t.n("ShaderNodeOutputMaterial");t.l(e.outputs[0],o.inputs[0]);obj("telon",mesh("telon",np.array([(-140,95,-20),(140,95,-20),(140,95,90),(-140,95,90)],float),np.array([(0,1,2,3)])),tl)
    c=camara("cam",24);bpy.context.scene.camera=c;mira(c,(0,-13,5.4),(0,10,5.8));saca(f"{out}/abismo.png")
def m_hormigon():
    m=bpy.data.materials.new("horm");t=N(m);a=t.ruido(.7,9,rough=.7);b=t.ruido(6,6);col=t.mix(a.outputs[0],(.26,.25,.235),(.56,.54,.50));t.bsdf(base=col,rug=.85,nor=t.bump(b.outputs[0],.4,.04,t.bump(a.outputs[0],.5,.1)));return m
def muro(rad,alto,z0,gr,mat,nu=360,juntas=24):
    giro("muro",[(rad,z0),(rad,z0+alto),(rad+.0,z0+alto),(rad+gr,z0+alto),(rad+gr,z0)],mat,nu=nu)
    for k in range(3):giro("cornisa",[(rad-.22,z0+alto*(k+1)/3-.35),(rad-.22,z0+alto*(k+1)/3),(rad+.02,z0+alto*(k+1)/3),(rad+.02,z0+alto*(k+1)/3-.35),(rad-.22,z0+alto*(k+1)/3-.35)],mat,nu=nu)
    for k in range(juntas):
        a=2*np.pi*k/juntas;V=[];w=.28
        for dz in(z0,z0+alto-.5):
            for r_,s in((rad-.45,-w),(rad-.45,w),(rad+.05,w),(rad+.05,-w)):V.append((r_*math.cos(a)-s*math.sin(a),r_*math.sin(a)+s*math.cos(a),dz))
        o=obj("pilar",mesh("pilar",np.array(V),np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])),mat);[setattr(p,"use_smooth",False) for p in o.data.polygons]
def dentro(out,W,spp):
    """Países Bajos secos, con el muro alrededor"""
    monta("NLD","dia",W,spp)
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("nube"):o.hide_render=True
    RI=8.6;AL=5.0;H=m_hormigon();n=500
    for o in list(bpy.context.scene.objects):
        if o.name.startswith("mar"):o.hide_render=False
    muro(RI,AL+3.4,-3.,.9,H,juntas=28)
    x=np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**1.7*70;X,Y=np.meshgrid(x,x);d=np.hypot(X,Y);an=d/95.;q=np.where(d>1e-6,np.sin(an)/np.maximum(d,1e-6),1/95.);V=np.stack([X*q*(95+AL),Y*q*(95+AL),np.cos(an)*(95+AL)-95],-1);V=V.reshape(-1,3);dd=np.hypot(V[:,0],V[:,1]);I=np.arange(n*(n-1)).reshape(n-1,n)[:,:-1].ravel();F=np.stack([I,I+1,I+n+1,I+n],-1);F=F[(dd[F]>RI+.35).all(1)];mo=mesh("mar2",V,F);at=mo.attributes.new("costa","FLOAT","POINT");at.data.foreach_set("value",np.clip((dd-RI-1.)/5,0,1).astype(np.float32));obj("mar2",mo,m_mar());sol("rel",(.1,-.45,.88),1.3,(1.,.95,.9),40);saca(f"{out}/NLD_muro.png")
def dique(out,W,spp):
    """desde el aire: un pozo de hormigón en medio del océano, con el país seco abajo"""
    limpia();motor(W,W*9//16,spp,False,.2);cielo_real(48,-40,.24,1.2);sol("sol",(-.42,-.30,.86),4.8,(1.,.92,.80),.8);H=m_hormigon();RI=7.4;pr=16.
    muro(RI,pr+.9,-pr,1.1,H,juntas=32);n=700;x=np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**1.6*150;X,Y=np.meshgrid(x,x);d=np.hypot(X,Y);Z=np.where(d<RI+.6,-pr-3.,-.25);mo=mesh("mar",np.stack([X,Y,Z],-1).reshape(-1,3),(lambda I:np.stack([I,I+1,I+n+1,I+n],-1))(np.arange(n*(n-1)).reshape(n-1,n)[:,:-1].ravel()));at=mo.attributes.new("costa","FLOAT","POINT");at.data.foreach_set("value",np.clip((d-RI-1.1)/6,0,1).ravel().astype(np.float32));obj("mar",mo,m_mar())
    m=bpy.data.materials.new("polder");t=N(m);v=t.n("ShaderNodeTexBrick");v.inputs["Scale"].default_value=1.3;v.inputs["Color1"].default_value=(.10,.30,.05,1);v.inputs["Color2"].default_value=(.22,.42,.07,1);v.inputs["Mortar"].default_value=(.03,.16,.25,1);v.inputs["Mortar Size"].default_value=.018;t.l(t.n("ShaderNodeTexCoord").outputs["Object"],v.inputs["Vector"]);t.bsdf(base=v.outputs[0],rug=.8);giro("polder",[(0,-pr+.05),(RI+.1,-pr+.05)],m)
    raiz,o,b=cuerpo("NLD");raiz.rotation_euler=(-math.pi/2,0,0);raiz.location=(.4,.9,-pr+.6);raiz.scale=(1.12,)*3
    sol("rel",(.05,-.2,.97),1.5,(1.,.96,.9),30);c=camara("cam",30);bpy.context.scene.camera=c;mira(c,(0,-11.5,29),(0,-.2,-5));saca(f"{out}/dique.png")
if __name__=="__main__":
    a=sys.argv;t=time.time();o=a[2]
    W,spp=(int(a[-2]),int(a[-1])) if a[1]!="valvula" else (0,0)
    if a[1]=="fondo":
        for i in a[3].split(","):monta(i,"dia",W,spp);saca(f"{o}/{i}_dia.png")
    if a[1] in("agua","altura"):
        for i in a[3].split(","):capa(a[1],i,o,W,spp)
    if a[1]=="globo":
        v,T=a[3].split(":")
        for q in T:globo(v,q,o,W,spp if q!="h" else 8)
    if a[1]=="grifo":grifo(True,o,W,spp);grifo(False,o,W,spp)
    if a[1]=="valvula":valvula(o)
    if a[1]=="picos":picos(o,W,spp)
    if a[1]=="abismo":abismo(o,W,spp)
    if a[1]=="dique":dique(o,W,spp)
    if a[1]=="dentro":dentro(o,W,spp)
    print("F t",round(time.time()-t),flush=True)
