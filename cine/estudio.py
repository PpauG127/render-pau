"""Decorado B: Luxemburgo de pie en su valle y los gigantes tras el horizonte. 1 unidad ~ 75 km en el suelo."""
from cine import *
RB=46.
GIG=[("Russia","ru",(96,64),17.,(.03,.16,.34),(.025,.075,.33)),("Canada","ca",(-96,62),8.2,(.12,.05,.012),(.55,.02,.02)),("China","cn",(104,36),7.6,(.12,.05,.012),(.52,.02,.018)),("United States of America","us",(-97,39),7.2,(.03,.16,.34),(.03,.05,.24)),("Brazil","br",(-54,-13),8.4,(.10,.045,.015),(.01,.25,.06)),("Australia","au",(134,-26),7.0,(.04,.2,.1),(.01,.03,.22)),("India","in",(80,22),7.4,(.10,.045,.015),(.75,.20,.03)),("Argentina","ar",(-65,-37),9.4,(.03,.16,.34),(.16,.42,.72)),("Algeria","dz",(2.6,28),6.4,(.10,.045,.015),(.01,.20,.07))]
def colinas(q):
    h=np.zeros(len(q));rn=np.random.default_rng(4)
    for i in range(18):
        a=rn.uniform(0,6.28);f=.35*1.17**i;h+=np.sin(q[:,0]*math.cos(a)*f+q[:,1]*math.sin(a)*f+rn.uniform(0,6))*.13/1.13**i
    return h*.55+.12
_es=None
def elev_s(lon,lat):
    global _es
    from scipy.ndimage import map_coordinates as mc
    if _es is None:_es=cv2.GaussianBlur(cv2.imread(B+"tex/Bump.jpg",0)[600:2000,4300:7600].astype(np.float32)/255,(0,0),7)
    return mc(_es,[(90-lat)*30-.5-600,(lon+180)*30-.5-4300],order=1,mode="nearest")
def bosque(S,Vs,n=5200):
    """árboles y pueblos en miniatura repartidos por el valle"""
    rn=np.random.default_rng(8);T=Vs[(np.hypot(Vs[:,0],Vs[:,1])<26)&(Vs[:,1]>-9)];r=np.hypot(T[:,0],T[:,1]);T=T[(r>2.3)&~((T[:,1]<1.2)&(abs(T[:,0])<5.5))];mancha=np.sin(T[:,0]*.9+1)+np.sin(T[:,1]*1.1)+np.sin((T[:,0]+T[:,1])*.7);I=rn.choice(len(T),min(n,len(T)),False,p=(lambda w:w/w.sum())(np.exp(1.6*mancha)));P=T[I]+rn.normal(0,.09,(len(I),3))*[1,1,0]
    a=np.linspace(0,2*np.pi,7)[:-1];V=[];F=[];k=0
    for p in P:
        h=rn.uniform(.16,.34);w=h*.34
        for z0,z1,q in((.1,.6,1.),(.38,1.,.72)):V+=[*(p+np.stack([np.cos(a)*w*q,np.sin(a)*w*q,np.full(6,h*z0)],-1)),p+[0,0,h*z1]];F+=[[k+i,k+(i+1)%6,k+6] for i in range(6)];k+=7
    m=bpy.data.materials.new("pino");t=N(m);z=t.ruido(.8,3);t.bsdf(base=t.mix(z.outputs[0],(.006,.035,.014),(.045,.10,.018)),rug=.8);obj("bosque",mesh("bosque",V,F,suave=False),m)
    H=T[rn.choice(len(T),26,False)];V=[];F=[];W=[];k=0;R=[];fr=0;VR=[]
    for c in H:
        for _ in range(rn.integers(5,11)):
            p=c+np.append(rn.normal(0,.42,2),0.);s=rn.uniform(.06,.11);g=rn.uniform(0,3.1);C=np.array([[-1,-.7],[1,-.7],[1,.7],[-1,.7]])@np.array([[math.cos(g),math.sin(g)],[-math.sin(g),math.cos(g)]])*s;V+=[*(np.c_[C,np.full(4,-.12)]+p),*(np.c_[C,np.full(4,s*1.1)]+p)];F+=[[k+i,k+(i+1)%4,k+4+(i+1)%4,k+4+i] for i in range(4)];k+=8
            C2=C*1.15;m0=(C2[0]+C2[3])/2;m1=(C2[1]+C2[2])/2;VR+=[*(np.c_[C2,np.full(4,s*1.1)]+p),np.append(m0,s*2.)+p,np.append(m1,s*2.)+p];R+=[[fr,fr+1,fr+5,fr+4],[fr+2,fr+3,fr+4,fr+5]];fr+=6
    m=bpy.data.materials.new("casa");t=N(m);t.bsdf(base=(.62,.55,.45),rug=.8,emi=(1.,.55,.18),emif=0.);S["ventanas"]=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0].inputs["Emission Strength"];obj("casas",mesh("casas",V,F,suave=False),m);obj("tejados",mesh("tejados",VR,R,suave=False),m_liso("teja",(.34,.075,.035),.75))
def lados(o):V=np.array([q.co for q in o.data.vertices]);return V.min(0),V.max(0)
def titan(D,nom,fl,c,alto,iris,parp):
    P=D[nom]
    if nom=="United States of America":P=[p for p in P if p[0][:,0].min()>-130 and p[0][:,0].max()<-60 and p[0][:,1].min()>24]
    if nom=="Russia":P=[p for p in P]
    G=plano(P,c,0,0,1e-4);b=max(G,key=lambda g:g.area).bounds;e=alto/(b[3]-b[1]);k0=alto/8.;o=pais("T"+fl,D|{nom:P},nom,c,"plano",m_esmalte("esmT"+fl,fl,fino=2.2/k0,mundo=False),esc=e,alto=.42*k0,fondo=-.42*k0,canto=.26*k0/e,area=(.17*k0/e)**2/2,paso=.12*k0/e,sim=.05*k0/e,amin=.02/e**2 if fl!="ca" else .2/e**2)
    mm=max(G,key=lambda g:g.area).simplify(.02/e);pl=shapely.maximum_inscribed_circle(mm).coords;cx,cy=pl[0][0]*e,pl[0][1]*e;rad=math.dist(pl[0],pl[1])*e;g=vacio("cara"+fl,o);g.rotation_euler=(math.pi/2,0,0);r=min(1.5*k0,max(.8*k0,rad*.40));g.location=(cx,-.55*k0,cy+r*.6);k=Cara("t"+fl,g,r,r*1.17,-r*2.15,r*2.7,m_liso("parpT"+fl,parp,.38,.5),iris=iris);return dict(o=o,c=k,b=(b[0]*e,b[1]*e,b[2]*e,b[3]*e),r=r,centro=(cx,cy))
def monta():
    limpia();D=paises();S={"tit":{}};S["dia"]=cielo_real(5.,-28);mt=m_tierra("campo",True);c0=(6.1,49.75)
    # suelo: Europa de verdad sobre una bola pequeña, así hay horizonte
    oc=esfera("mar",RB,m_liso("mar",(.006,.045,.07),.12,.0),256,128);T=[]
    for n,P in D.items():
        if n in("Antarctica","Luxembourg"):continue
        P=[p for p in P if np.max(xyz(p[0][:,0],p[0][:,1])@xyz(*c0))>math.cos(.26)]
        if not P:continue
        k=6371/75/RB
        G=plano(P,c0,.0003,.00035,1e-5);v=[];f=[];
        for g in G:
            g=g.intersection(shapely.Point(0,0).buffer(.62))
            for q in(g.geoms if hasattr(g,"geoms") else [g]):
                if q.is_empty or q.area<1e-5 or q.geom_type!="Polygon":continue
                V,F,RR,d=malla(q,3.2e-6 if q.distance(shapely.Point(0,0))<.09 else 1.4e-5,.0016,.0025);T.append((V,F,RR,d))
    o=0;VV=[];FF=[];UV=[];rng=np.random.default_rng(1)
    e,no,z=base(0,90)
    for V,F,RR,d in T:
        u=inv(V,c0);lon=np.degrees(np.arctan2(u[:,1],u[:,0]));lat=np.degrees(np.arcsin(u[:,2]));q=V*k*RB;rr=np.hypot(q[:,0],q[:,1]);a=rr/RB;s=np.where(rr>1e-9,np.sin(a)/np.maximum(rr,1e-9),0);n=np.stack([q[:,0]*s,q[:,1]*s,np.cos(a)],-1);h=.16*np.sqrt(1-(1-d)**2)+.02+(elev_s(lon,lat)*3.4+colinas(q))*d*np.clip((rr-1.3)/2.5,0,1);top=n*(RB+h)[:,None];bi=np.concatenate([np.arange(i,i+m) for i,m in RR]);bot=n[bi]*(RB-.1);VV+=[top,bot];w=np.stack([(lon+180)/360,(lat+90)/180],-1);UV+=[w,w[bi]];FF.append(F+o);j=len(V);t=0
        for i,m in RR:A=np.arange(i,i+m);Z=np.roll(A,-1);ja=o+j+t+np.arange(m);jz=np.roll(ja,-1);FF+=[np.stack([A+o,ja,jz],-1),np.stack([A+o,jz,Z+o],-1)];t+=m
        o+=len(V)+len(bi)
    S["suelo"]=obj("suelo",mesh("suelo",np.concatenate(VV),np.concatenate(FF),{"mundo":np.concatenate(UV)}),mt);S["suelo"].location=oc.location=(0,0,-RB);nv=np.concatenate(VV)-[0,0,RB];bosque(S,nv[nv[:,2]>-RB*.4])
    # Luxemburgo
    G=plano(D["Luxembourg"],c0);b=G[0].bounds;al=1.75;e=al/(b[3]-b[1]);L=vacio("Lux");lx=pais("lux",D,"Luxembourg",c0,"plano",m_esmalte("esmlu","lu",fino=7,mundo=False),L,esc=e,alto=.17,fondo=-.13,canto=.085/e,area=(.022/e)**2/2,paso=.016/e,sim=.004/e);lx.location=(-(b[0]+b[2])/2*e,0,-b[1]*e)
    g=vacio("caralux",L);g.rotation_euler=(math.pi/2,0,0);g.location=(0,-.20,al*.60);S["lux"]=Cara("lux",g,.285,.33,-.565,.62,m_liso("parpLU",(.62,.60,.58),.38,.5),iris=(.03,.20,.42));S["L"]=L;L.location=(0,0,.2);S["alto"]=al
    for q in GIG:S["tit"][q[1]]=titan(D,*q)
    # botón
    B0=vacio("boton");nu=64
    def torno(n,pf,mat,pa):
        a=np.linspace(0,2*np.pi,nu,endpoint=False);V=np.concatenate([np.stack([p[0]*np.cos(a),p[0]*np.sin(a),np.full(nu,p[1])],-1) for p in pf]);F=np.concatenate([np.stack([i*nu+np.arange(nu),i*nu+(np.arange(nu)+1)%nu,(i+1)*nu+(np.arange(nu)+1)%nu,(i+1)*nu+np.arange(nu)],-1) for i in range(len(pf)-1)]);return obj(n,mesh(n,V,F),mat,pa)
    cr=m_liso("cromo",(.55,.56,.60),.16,0,1.);torno("base",[(1.02,-.6),(1.02,.10),(1.0,.15),(.95,.18),(.88,.18),(.84,.16),(.82,.10),(.82,0)],cr,B0);t=np.linspace(0,1,14);S["tecla"]=torno("tecla",[(.79,-.2),(.79,.20)]+[(.79*math.cos(x*math.pi/2)**.6 if x<1 else .0001,.20+.20*math.sin(x*math.pi/2)) for x in t],m_liso("rojo",(.72,.008,.012),.16,1.,emi=(1.,.02,.01),emif=.35),B0);S["boton"]=B0
    S["cam"]=camara();bpy.context.scene.camera=S["cam"];return S
