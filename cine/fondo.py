"""Fondos: el mapa de verdad en relieve, visto desde el aire, con el hueco del país protagonista. python fondo.py ID dia|ocaso|noche out W spp"""
from piezas import *
from scipy.ndimage import map_coordinates
def m_suelo(noche):
    m=bpy.data.materials.new("suelo");t=N(m);a=t.tex("tex/Albedo.jpg","mundo",interp="Cubic");h=t.n("ShaderNodeHueSaturation");h.inputs["Saturation"].default_value=1.22;h.inputs["Value"].default_value=1.55;t.l(a.outputs[0],h.inputs["Color"]);col=h.outputs[0]
    n1=t.ruido(.9,9,rough=.62);n2=t.ruido(.22,4);col=t.mix(.55,col,t.mix(n1.outputs[0],(.45,.55,.38),(1.45,1.35,1.1)),"MULTIPLY");col=t.mix(.35,col,t.mix(n2.outputs[0],(.6,.8,.5),(1.3,1.15,.95)),"MULTIPLY");n3=t.ruido(5.5,8,rough=.65);b=t.bump(n3.outputs[0],.45,.05);b=t.bump(n1.outputs[0],.5,.22,b);bs=t.bsdf(base=col,rug=.82,nor=b)
    if noche:
        c=t.tex("tex/noche.jpg","mundo",False);v=t.n("ShaderNodeTexVoronoi");v.inputs["Scale"].default_value=7.;t.l(t.n("ShaderNodeTexCoord").outputs["Object"],v.inputs["Vector"]);r=t.n("ShaderNodeMapRange");r.inputs[1].default_value=.0;r.inputs[2].default_value=.16;r.inputs[3].default_value=1;r.inputs[4].default_value=0;t.l(v.outputs["Distance"],r.inputs[0]);k=t.mat("MULTIPLY",t.mat("ADD",t.mat("POWER",c.outputs[0],.7),.03),t.mat("ADD",t.mat("POWER",r.outputs[0],1.5),.10));t.l(t.mat("MULTIPLY",k,11.),bs.inputs["Emission Strength"]);bs.inputs["Emission Color"].default_value=(1.,.55,.18,1)
    return m
def m_mar():
    m=bpy.data.materials.new("mar");t=N(m);at=t.n("ShaderNodeAttribute",attribute_name="costa");r=t.n("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=0;e[0].color=(.07,.46,.46,1);e[1].position=1;e[1].color=(.006,.055,.13,1)
    for p,c in((.10,(.03,.30,.36,1)),(.32,(.012,.13,.24,1))):q=e.new(p);q.color=c
    t.l(at.outputs["Fac"],r.inputs[0]);n=t.ruido(1.3,5,rough=.55);n2=t.ruido(4.5,4);b=t.bump(n.outputs[0],.30,.12);b=t.bump(n2.outputs[0],.16,.03,b);t.bsdf(base=r.outputs[0],rug=.24,ior=1.33,nor=b);return m
def telon(luz_):
    """cielo que solo ve la cámara: degradado limpio detrás del planeta"""
    t=bpy.context.scene.world.node_tree;o=[n for n in t.nodes if n.type=="OUTPUT_WORLD"][0];ant=o.inputs[0].links[0].from_socket;tc=t.nodes.new("ShaderNodeTexCoord");s=t.nodes.new("ShaderNodeSeparateXYZ");t.links.new(tc.outputs["Generated"],s.inputs[0]);r=t.nodes.new("ShaderNodeValToRGB");e=r.color_ramp;C={"dia":((.0,(.70,.86,1.)),(.35,(.22,.52,.95)),(1.,(.03,.17,.58))),"ocaso":((.0,(1.,.62,.30)),(.3,(.92,.36,.24)),(.6,(.42,.20,.42)),(1.,(.09,.09,.30))),"noche":((.0,(.05,.13,.34)),(.4,(.015,.04,.15)),(1.,(.004,.010,.05)))}[luz_]
    e.elements[0].position=C[0][0];e.elements[0].color=(*C[0][1],1);e.elements[1].position=C[-1][0];e.elements[1].color=(*C[-1][1],1)
    for p,c in C[1:-1]:q=e.elements.new(p);q.color=(*c,1)
    m=t.nodes.new("ShaderNodeMapRange");m.inputs[1].default_value=-.40;m.inputs[2].default_value=-.20;t.links.new(s.outputs[2],m.inputs[0]);t.links.new(m.outputs[0],r.inputs[0]);b=t.nodes.new("ShaderNodeBackground");b.inputs[1].default_value={"dia":1.15,"ocaso":1.1,"noche":1.}[luz_];t.links.new(r.outputs[0],b.inputs[0]);l=t.nodes.new("ShaderNodeLightPath");x=t.nodes.new("ShaderNodeMixShader");t.links.new(l.outputs["Is Camera Ray"],x.inputs[0]);t.links.new(ant,x.inputs[1]);t.links.new(b.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
MAPAS={"m_alto":["PER","BOL","ECU"],"m_gnq":["GNQ"],"m_gran":["VEN","COL","ECU"],"m_andes":["ECU","COL","PER"],"m_chl":["CHL"]}
def cam_mapa(ids):
    B0=np.array([PS[i]["mb"] for i in ids]);a,b=B0[:,:2].min(0);d,e=B0[:,2:].max(0)
    if ids==["PER","BOL","ECU"]:y=lambda l:-1240*1.25*math.log(math.tan(math.pi/4+.4*math.radians(l)));a,d=[1240*math.radians(q) for q in(-84,-56)];b,e=y(3.2),y(-27);return ((a+d)/2,(b+e)/2),1040/(e-b)
    if len(ids)==1:
        z=min(PS[ids[0]]["zb"]*.62,880/(e-b));return (((a+d)/2,(b+e)/2) if z<PS[ids[0]]["zb"]*.6 else tuple(PS[ids[0]]["c"])),z
    z=min(1500/(d-a),800/(e-b));return ((a+d)/2,(b+e)/2-60/z),z
def monta(id,luz_,W,spp,esc=.52,RB=95.,H=None):
    limpia();motor(W,W*9//16,spp,False,{"dia":.25,"ocaso":.15,"noche":.55}[luz_]);mapa=id in MAPAS;ids=MAPAS.get(id,[id]);p=PS[ids[0]];k=p["zb"]/100*esc;c=np.array(p["c"]);
    if mapa:c,z=cam_mapa(ids);c=np.array(c);k=z/100;RB=1e4
    D=74/k;RAD=70.
    def suelo(q):return np.stack([(q[:,0]-c[0])*k,-(q[:,1]-c[1])*k],-1)
    def curva(x,y,h):
        d=np.hypot(x,y);a=d/RB;s=np.where(d>1e-6,np.sin(a)/np.maximum(d,1e-6),1/RB);return np.stack([x*s*(RB+h),y*s*(RB+h),np.cos(a)*(RB+h)-RB],-1)
    disco=shapely.Point(0,0).buffer(RAD);V=[];F=[];U=[];n=0;tierra=[];prop=[]
    vista=shapely.box(-12.5,-7.5,12.5,7.5) if mapa else shapely.Polygon([(-16,-13),(16,-13),(66,66),(-66,66)])
    for pid,R in MP["mundo"].items():
        RR0=PS[pid]["rings"] if pid in ids else R
        for r in RR0:
            q=np.array(r,float)
            if q[:,0].max()<c[0]-D or q[:,0].min()>c[0]+D or q[:,1].max()<c[1]-D or q[:,1].min()>c[1]+D:continue
            g=Polygon(suelo(q)).buffer(0).intersection(vista)
            if g.is_empty:continue
            for g in(g.geoms if hasattr(g,"geoms") else [g]):
                if g.geom_type!="Polygon" or g.area<.004:continue
                tierra.append(g)
                if pid in ids:prop.append(g);continue
                dcam=g.distance(shapely.Point(0,-9));g=g.simplify(.01+.0006*dcam).buffer(-.045-.0012*dcam,join_style=1)
                for g in(g.geoms if hasattr(g,"geoms") else [g]):
                    if g.is_empty or g.area<.003:continue
                    a=math.sqrt(g.area);lado=.11+.006*dcam;v,f,RR,d=malla(g,lado**2/2,min(.17,a*.15),lado*.8);wx=v[:,0]/k+c[0];wy=-v[:,1]/k+c[1];lon,lat=lonlat(wx,wy);h=.24*min(1,a)*(.3+.7*np.sqrt(1-(1-d)**2))+elev(lon,lat)*1.9*d*min(1,a/3)
                    top=curva(v[:,0],v[:,1],h);bi=np.concatenate([np.arange(i,i+m) for i,m in RR]);bot=curva(v[bi,0],v[bi,1],np.full(len(bi),-.5));w=np.stack([((lon+180)/360)%1,(lat+90)/180],-1);V+=[top,bot];U+=[w,w[bi]];F.append(f+n);t=0
                    for i,m in RR:A=np.arange(i,i+m);Z=np.roll(A,-1);ja=n+len(v)+t+np.arange(m);jz=np.roll(ja,-1);F+=[np.stack([A+n,ja,jz],-1),np.stack([A+n,jz,Z+n],-1)];t+=m
                    n+=len(v)+len(bi)
    if F:obj("suelo",mesh("suelo",np.concatenate(V),np.concatenate(F),{"mundo":np.concatenate(U)}),m_suelo(luz_=="noche"))
    # mar con el color de la profundidad cerca de la costa; el hueco del protagonista se hunde
    un=shapely.unary_union(tierra) if tierra else shapely.Point(999,999).buffer(1);n1=420;x=np.sign(np.linspace(-1,1,n1))*np.abs(np.linspace(-1,1,n1))**1.7*(14 if mapa else RAD);X,Y=np.meshgrid(x,x);P=shapely.points(X.ravel(),Y.ravel());shapely.prepare(un);co=np.clip(shapely.distance(un.simplify(.05),P)/(2.6 if not mapa else 1.8),0,1);O=curva(X.ravel(),Y.ravel(),np.zeros(n1*n1));i=np.arange(n1*(n1-1)).reshape(n1-1,n1)[:,:-1].ravel();mo=mesh("mar",O,np.stack([i,i+1,i+n1+1,i+n1],-1));at=mo.attributes.new("costa","FLOAT","POINT");at.data.foreach_set("value",co.astype(np.float32));obj("mar",mo,m_mar())
    for g in prop:
        q=g.simplify(.02).buffer(-.05,join_style=1)
        for q in(q.geoms if hasattr(q,"geoms") else [q]):
            if q.is_empty or q.area<.05:continue
            v,f,RR,d=malla(q,.05,.2,.2);obj("hoyo",mesh("hoyo",curva(v[:,0],v[:,1],np.full(len(v),.03)),f),m_liso("roca",(.10,.062,.038),.95))
    # nubes bajas: motas blandas lejos
    rn=np.random.default_rng(abs(hash(id))%9999 if 0 else sum(map(ord,id)));mn=m_humo((.96,.96,.97)) if luz_!="noche" else m_humo((.25,.30,.45))
    for j in range(0 if mapa else 24):
        an=rn.uniform(-1.05,1.05);r=rn.uniform(26,58);x,y=math.sin(an)*r,math.cos(an)*r-8;z=rn.uniform(2.6,5.2)
        for q in range(4):
            s=rn.uniform(1.2,2.9);P3=curva(np.array([x+rn.normal(0,2.2)]),np.array([y+rn.normal(0,1.)]),np.array([z+rn.normal(0,.25)]))[0];o=esfera("nube",1,mn,40,20) if j==0 and q==0 else obj("nube",bpy.data.meshes["nube"]);o.location=P3;o.scale=(s*1.9,s*1.1,s*.42);o.color=(1,1,1,.55)
    # luz
    if luz_=="dia":cielo_real(38,-40,.20,1.3);sol("sol",(-.62,-.15,.72),4.6,(1.,.90,.76),1.)
    elif luz_=="ocaso":cielo_real(6,-32,.42,2.6);sol("sol",(-.86,.42,.30),6.,(1.,.55,.27),1.2);sol("rel",(.3,-.7,.6),.55,(.55,.68,1.),10)
    else:cielo((.010,.020,.062),1.);sol("luna",(.55,.25,.62),.85,(.50,.64,1.),2.)
    telon(luz_)
    cm=camara("cam",26);bpy.context.scene.camera=cm;mira(cm,(0,-12.5,10.4),(0,4.2,-1.2));
    if mapa:cm.data.type='ORTHO';cm.data.ortho_scale=22.;mira(cm,(0,0,30),(0,0,0),(0,1,0));return
    cm.data.dof.use_dof=True;cm.data.dof.focus_distance=14.5;cm.data.dof.aperture_fstop=.12
if __name__=="__main__":
    a=sys.argv
    for l in a[2].split(","):
        t=time.time();monta(a[1],l,int(a[4]),int(a[5]));s=bpy.context.scene;s.render.image_settings.color_mode="RGB";s.render.filepath=f"{a[3]}/{a[1]}_{l}.png";bpy.ops.render.render(write_still=True);print("F fondo",a[1],l,round(time.time()-t,1),flush=True)
