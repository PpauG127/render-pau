from cine import *
R=10.;SOL=xyz(np.array([46.]),np.array([9.]))[0];SOL=SOL/np.linalg.norm(SOL)
def marco(n,lon,lat,h,giro=0.):
    e,no,z=base(lon,lat);g=vacio(n);M=Matrix((e,no,z)).transposed();g.rotation_mode="QUATERNION";g.rotation_quaternion=(M@Matrix.Rotation(giro,3,"X")).to_quaternion();g.location=z*(R+h);return g
def monta(sol_=SOL):
    limpia();SOLN[0]=tuple(sol_);D=paises();cielo();S={}
    S["oc"]=esfera("oceano",R,m_oceano());mt=m_tierra();S["tierra"]=mt
    prot={"Russia":("ru",(95,62)),"Kazakhstan":("kz",(67,48)),"China":("cn",(104,36)),"Luxembourg":("lu",(6.1,49.8))}
    ref=base(62,42)[2];T=[]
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
    d=losa(D["Kazakhstan"],(67,48),"globo",area=8e-6,canto=.004,relieve=.5,alto=.004,sim=.0006,paso=.005);S["hoyo"]=obj("hoyo",mesh("hoyo",d["v"],d["f"],{"mundo":d["uv2"]}),m_liso("roca",(.035,.022,.016),.9))
    cr=xyz(95,62)*10.3;ck=xyz(67,48)*10.3;cc=xyz(104,36)*10.3
    S["nubes"]=esfera("nubes",R+.42,m_nubes([(tuple(cr),3.4,5.4),(tuple(xyz(60,60)*10.3),1.8,3.2),(tuple(xyz(130,64)*10.3),2.2,3.6),(tuple(ck),1.6,2.6),(tuple(cc),1.5,2.6)]));S["aire"]=esfera("aire",R*1.06,m_aire(tuple(sol_)),192,96)
    for q in(S["aire"],):q.visible_shadow=False;q.visible_diffuse=False;q.visible_glossy=False
    g=marco("cr",98,63.5,.27);pr=m_liso("parpRU",(.025,.075,.33),.38,.5);S["rus"]=Cara("rus",g,.60,.72,-1.45,1.75,pr,iris=(.03,.16,.34),curva=10.24)
    g=marco("cc",103,36.5,.31);S["chn"]=Cara("chn",g,.42,.56,-1.0,1.2,m_liso("parpCN",(.52,.02,.018),.38,.5),iris=(.12,.05,.012),curva=10.22)
    S["sol"]=sol("sol",sol_,5.2,(1.,.80,.58),.8);S["fill"]=sol("fill",xyz(100,30),.42,(.45,.62,1.),20);S["fill"].data.specular_factor=.12;S["cam"]=camara();bpy.context.scene.camera=S["cam"];return S
