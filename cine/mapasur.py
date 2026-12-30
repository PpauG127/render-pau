"""Sudamérica desde arriba con los países como piezas de su bandera; los que faltan son un agujero negro con el borde al rojo. python mapasur.py out W spp nombre=ID,ID nombre2=..."""
from fondo import *
IDS=["CHL","ARG","URY","PRY","BOL","PER","ECU","COL","VEN","BRA"]
CAMBIA={};VISTA=[None]
def m_emi(n,c,f):
    m=bpy.data.materials.new(n);t=N(m);e=t.n("ShaderNodeEmission");e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=f;o=t.n("ShaderNodeOutputMaterial");t.l(e.outputs[0],o.inputs[0]);return m
def sur(faltan,W,spp,noche=False):
    limpia();motor(W,W*9//16,spp,False,.25 if not noche else .1);y=lambda l:-1550*math.log(math.tan(math.pi/4+.4*math.radians(l)));a,b=y(13.5),y(-56.5);z=11.6/(b-a);k=z;c=np.array([1240*math.radians(-58.)+3.4/k,(a+b)/2])
    
    if VISTA[0]:k=z=VISTA[0][2];c=np.array(VISTA[0][:2])
    vista=shapely.box(-12.5,-7.5,12.5,7.5);D=14/k;s2=lambda q:np.stack([(q[:,0]-c[0])*k,-(q[:,1]-c[1])*k],-1);tierra=[];V=[];F=[];U=[];n=0
    def pieza(g,h0,rel,canto,lado,W_,bv=None,mb=None):
        nonlocal n
        v,f,RR,d=malla(g,lado**2/2,min(canto,math.sqrt(g.area)*.15),lado*.8);wx=v[:,0]/k+c[0];wy=-v[:,1]/k+c[1];lon,lat=lonlat(wx,wy);h=h0*(.35+.65*np.sqrt(1-(1-d)**2))+elev(lon,lat)*rel*d;bi=np.concatenate([np.arange(i,i+m) for i,m in RR]);top=np.stack([v[:,0],v[:,1],h],-1);bot=np.stack([v[bi,0],v[bi,1],np.full(len(bi),-.4)],-1)
        u=np.stack([((lon+180)/360)%1,(lat+90)/180],-1) if mb is None else np.clip(np.stack([(wx-mb[0])/(mb[2]-mb[0]),1-(wy-mb[1])/(mb[3]-mb[1])],-1),.004,.996);t=0;o=len(v);f2=[f]
        for i,m in RR:A=np.arange(i,i+m);Z=np.roll(A,-1);ja=o+t+np.arange(m);jz=np.roll(ja,-1);f2+=[np.stack([A,ja,jz],-1),np.stack([A,jz,Z],-1)];t+=m
        return np.concatenate([top,bot]),np.concatenate(f2),np.concatenate([u,u[bi]])
    rojo=m_emi("rojo",(1.,.035,.01),2.6);neg=m_emi("nada",(.002,.0015,.004),1.)
    for pid,R in MP["mundo"].items():
        prota=pid in IDS
        for r in (PS[pid]["rings"] if prota else R):
            q=np.array(r,float)
            if q[:,0].max()<c[0]-D or q[:,0].min()>c[0]+D or q[:,1].max()<c[1]-D or q[:,1].min()>c[1]+D:continue
            g=Polygon(s2(q)).buffer(0).intersection(vista)
            for g in(g.geoms if hasattr(g,"geoms") else [g]):
                if g.is_empty or g.geom_type!="Polygon" or g.area<.002:continue
                tierra.append(g)
                if pid in faltan:
                    g=g.simplify(.012).buffer(-.03,join_style=1)
                    for g in(g.geoms if hasattr(g,"geoms") else [g]):
                        if g.is_empty or g.area<.004:continue
                        v,f,RR,d=malla(g,.05,.2,.2);obj("hoyo",mesh("hoyo",np.stack([v[:,0],v[:,1],np.full(len(v),.04)],-1),f),neg)
                        if g.area>.02:
                            P=np.array(g.exterior.coords)[:-1];cu=bpy.data.curves.new("b","CURVE");cu.dimensions="3D";cu.bevel_depth=.02;sp=cu.splines.new("POLY");sp.points.add(len(P)-1);sp.use_cyclic_u=True
                            for w,p in zip(sp.points,P):w.co=(p[0],p[1],.07,1)
                            o=bpy.data.objects.new("borde",cu);bpy.context.scene.collection.objects.link(o);cu.materials.append(rojo)
                    continue
                g=g.simplify(.007).buffer(-.022,join_style=1)
                for g in(g.geoms if hasattr(g,"geoms") else [g]):
                    if g.is_empty or g.area<.003:continue
                    if prota:
                        v,f,u=pieza(g,.34,.85,.16,.05,0,mb=PS[pid]["mb"]);obj(pid,mesh(pid,v,f,{"bandera":u}),bpy.data.materials.get("e"+pid) or m_esmalte("e"+pid,CAMBIA.get(pid,pid),fino=3.,mundo=False))
                    else:
                        v,f,u=pieza(g,.12,.9,.12,.08,0);V.append(v);F.append(f+n);U.append(u);n+=len(v)
    obj("suelo",mesh("suelo",np.concatenate(V),np.concatenate(F),{"mundo":np.concatenate(U)}),m_suelo(noche))
    un=shapely.unary_union(tierra);n1=560;X,Y=np.meshgrid(np.linspace(-13,13,n1),np.linspace(-8,8,n1));P=shapely.points(X.ravel(),Y.ravel());shapely.prepare(un);co=np.clip(shapely.distance(un.simplify(.03),P)/1.5,0,1);i=np.arange(n1*(n1-1)).reshape(n1-1,n1)[:,:-1].ravel();mo=mesh("mar",np.stack([X.ravel(),Y.ravel(),np.zeros(n1*n1)],-1),np.stack([i,i+1,i+n1+1,i+n1],-1));at=mo.attributes.new("costa","FLOAT","POINT");at.data.foreach_set("value",co.astype(np.float32));obj("mar",mo,m_mar())
    if noche:cielo((.02,.035,.09),1.);sol("luna",(-.55,.35,.55),1.5,(.55,.68,1.),2.)
    else:cielo_real(38,-40,.20,1.3);sol("sol",(-.62,.30,.62),4.6,(1.,.90,.76),1.)
    cm=camara("cam",26);bpy.context.scene.camera=cm;cm.data.type="ORTHO";cm.data.ortho_scale=22.;mira(cm,(0,0,30),(0,0,0),(0,1,0))
    return k,c
if __name__=="__main__":
    a=sys.argv
    for e in a[4:]:
        t=time.time();nm,l=e.split("=");CAMBIA.clear();VISTA[0]=None
        if nm[0]=="u":
            for q in l.split(","):
                if q:CAMBIA[q]="URY"
            l="";v=dict(uM=(-2150.,-505.,.0165),uE=(-65.,-912.,.040),uE0=(-65.,-912.,.040)).get(nm)
            if v:VISTA[0]=v;IDS[:]=["MEX","ESP","COL","VEN","ECU"]
        if nm[0]=="w":
            L_=[q for q in l.split(",") if q] or [q for q in nm[1:].split("_")];mb=np.array([PS[q]["mb"] for q in L_]);x0,y0,x1,y1=mb[:,0].min(),mb[:,1].min(),mb[:,2].max(),mb[:,3].max();VISTA[0]=((x0+x1)/2,(y0+y1)/2,min(10./(x1-x0),6.4/(y1-y0)));IDS[:]=[q for q in PS if q not in("ATA","RUS")]
        nn=nm.endswith("N");k,c=sur([q for q in l.split(",") if q],int(a[2]),int(a[3]),nn);s=bpy.context.scene
        if nm.endswith("z"):q=PS["URY"]["c"];x,y=(q[0]-c[0])*k,-(q[1]-c[1])*k;s.camera.data.ortho_scale=6.4;mira(s.camera,(x,y,30),(x,y,0),(0,1,0))
        s.render.image_settings.color_mode="RGB";s.render.filepath=f"{a[1]}/{nm}.png";bpy.ops.render.render(write_still=True);print("F sur",nm,k,list(c),round(time.time()-t),flush=True)
