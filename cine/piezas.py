"""Piezas de los personajes en 3D: cuerpos a varios giros, ojos, párpados, cejas y bocas. python piezas.py cuerpo ARG 0,5 out [k] | cara out"""
from cine import *;import json,sys,time
MP=json.load(open(B+"mapa.json"));PS=MP["paises"];KW=1240.;LON0=0.
def lonlat(x,y):return LON0+np.degrees(x/KW),np.degrees((np.arctan(np.exp(-np.asarray(y)/KW*.8))-np.pi/4)/.4)
R_OJO=.80;SEP=.87;OY=.46;BY=-1.5;BW=1.75;ALTO=.46
def dientes():pass
def luz(rim=True):
    """llave cálida arriba a la izquierda, relleno de cielo y contraluz frío: la misma luz para todos"""
    w=bpy.data.worlds.new("w");bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();tc=t.nodes.new("ShaderNodeTexCoord");s=t.nodes.new("ShaderNodeSeparateXYZ");t.links.new(tc.outputs["Generated"],s.inputs[0]);r=t.nodes.new("ShaderNodeValToRGB");e=r.color_ramp.elements;e[0].position=.0;e[0].color=(.10,.085,.07,1);e[1].position=1;e[1].color=(.20,.42,.85,1);k=r.color_ramp.elements.new(.52);k.color=(.95,.82,.68,1);k=r.color_ramp.elements.new(.46);k.color=(.22,.20,.17,1);m=t.nodes.new("ShaderNodeMapRange");m.inputs[1].default_value=-1;t.links.new(s.outputs[2],m.inputs[0]);t.links.new(m.outputs[0],r.inputs[0]);b=t.nodes.new("ShaderNodeBackground");b.inputs[1].default_value=.75;t.links.new(r.outputs[0],b.inputs[0]);o=t.nodes.new("ShaderNodeOutputWorld");t.links.new(b.outputs[0],o.inputs[0])
    sol("llave",(-.55,-.80,.62),3.3,(1.,.86,.68),4.);sol("contra",(.75,.55,.45),3.6,(.62,.80,1.),3.)
    f=foco("ventana",(-9,-16,9),(0,0,0),1500,(1.,.95,.88),5.);return f
def cam(ppbu,box,D=42.):
    """1 BU en el plano y=0 = ppbu píxeles; box en BU (x0,z0,x1,z1) respecto al centro de la cara"""
    s=bpy.context.scene;W=math.ceil((box[2]-box[0])*ppbu);H=math.ceil((box[3]-box[1])*ppbu);c=camara();c.location=(0,-D,0);c.rotation_mode="XYZ";c.rotation_euler=(math.pi/2,0,0);d=c.data;d.sensor_fit="HORIZONTAL";d.sensor_width=36;wb=W/ppbu;d.lens=D*36/wb;d.shift_x=((box[0]+box[2])/2)/wb;d.shift_y=((box[1]+box[3])/2)/wb;s.camera=c;s.render.resolution_x=W;s.render.resolution_y=H;s.render.film_transparent=True;return W,H
def cuerpo(id):
    p=PS[id];z=p["zb"]/100;c=p["c"];mb=p["mb"];lx,ly=10.6,9.4;caja=shapely.box(-lx,-ly,lx,ly);V=[];F=[];U=[];n=0;bx=[1e9,1e9,-1e9,-1e9]
    G=[]
    for r in p["rings"]:
        q=np.array(r,float);q=np.stack([(q[:,0]-c[0])*z,-(q[:,1]-c[1])*z],-1);g=Polygon(q).buffer(0)
        if g.is_empty or g.area<.02 or not g.intersects(caja):continue
        g=g.simplify(.008).buffer(.03,join_style=1).buffer(-.02,join_style=1);G+=list(g.geoms) if hasattr(g,"geoms") else [g]
    raiz=vacio("raiz")
    for g in G:
        a=math.sqrt(g.area);canto=min(.26,a*.16);v,f,RR,d=malla(g,(.095)**2/2,canto,.075);wx=v[:,0]/z+c[0];wy=-v[:,1]/z+c[1];lon,lat=lonlat(wx,wy);e=elev(lon,lat) if id!='ATA' else .25*np.abs(np.sin(v[:,0]*1.7)*np.cos(v[:,1]*1.3));perf=np.sqrt(1-(1-d)**2);cerca=np.clip((np.hypot(v[:,0]/2.3,(v[:,1]+.25)/1.9)-1)*2,0,1)
        h=(ALTO*min(1,a/2.5))*(.30+.70*perf)+(np.clip(e,0,.8)*.75)*d*cerca;u=np.clip(np.stack([(wx-mb[0])/(mb[2]-mb[0]),1-(wy-mb[1])/(mb[3]-mb[1])],-1),.004,.996)
        top=np.stack([v[:,0],-h,v[:,1]],-1);bi=np.concatenate([np.arange(i,i+m) for i,m in RR]);bot=np.stack([v[bi,0],np.full(len(bi),.45*min(1,a/2.5)),v[bi,1]],-1);V+=[top,bot];U+=[u,u[bi]];F.append(f+n);t=0
        for i,m in RR:A=np.arange(i,i+m);Z=np.roll(A,-1);ja=n+len(v)+t+np.arange(m);jz=np.roll(ja,-1);F+=[np.stack([A+n,ja,jz],-1),np.stack([A+n,jz,Z+n],-1)];t+=m
        n+=len(v)+len(bi);b=g.bounds;bx=[min(bx[0],b[0]),min(bx[1],b[1]),max(bx[2],b[2]),max(bx[3],b[3])]
    mt=m_esmalte("esm"+id,id[:3],fino=2.2,mundo=False);o=obj("cuerpo",mesh("cuerpo",np.concatenate(V),np.concatenate(F),{"bandera":np.concatenate(U)}),mt,raiz);return raiz,o,[max(bx[0],-lx),max(bx[1],-ly),min(bx[2],lx),min(bx[3],ly)]
def piel(id):
    """color de los párpados: el de la bandera a la altura de los ojos"""
    p=PS[id];im=cv2.imread(B+f"fl/{id}.png");H,W=im.shape[:2];z=p["zb"]/100;mb=p["mb"];w=(mb[2]-mb[0])*z;ox=(p["c"][0]-mb[0])*z;oy=(p["c"][1]-mb[1])*z;C=[]
    for k in(-1,1):
        x,y=ox+k*SEP,oy-OY;a=im[int(max(0,(y-.7)/w*W)):int(max(1,(y+.7)/w*W)),int(max(0,(x-.7)/w*W)):int(max(1,(x+.7)/w*W))].reshape(-1,3);q=a//32;u,n=np.unique(q,axis=0,return_counts=True);C.append(np.median(a[(q==u[n.argmax()]).all(1)],0)[::-1])
    return [val(q,.94) for q in C]
def guarda(n):s=bpy.context.scene;s.render.filepath=n;s.render.image_settings.color_mode="RGBA";bpy.ops.render.render(write_still=True)
PS["CHLM"]=dict(PS["CHL"],zb=1.15)
def hace_cuerpo(id,giros,out,ppbu=120,spp=40):
    e={"CHLM":.476,"CUB":.68,"NPL":.74,"NZL":.74,"JPN":.78,"ITA":.86,"GBR":.86,"RUS":.92}.get(id,1.)
    limpia();motor(100,100,spp,False,.35);luz();raiz,o,b=cuerpo(id);g=vacio("cara",raiz);g.rotation_euler=(math.pi/2,0,0);g.location=(0,-ALTO,OY*e);k=Cara("c",g,R_OJO*e,SEP*e,BY*e,BW*e,m_liso("p",(.5,.5,.5)));k.pose(dict(cierra=.1));k.pon_boca(dict(ab=.0,son=.2))
    for q in [*k.ojos,*k.sup,*k.inf,*k.cj]:q.visible_camera=False
    for q in k.mb.values():q.hide_render=True
    m=.75;bb=[min(b[0],-1)-m,min(b[1],-1)-m,max(b[2],1)+m,max(b[3],1)+m];W,H=cam(ppbu,bb)
    for a in giros:t=time.time();raiz.rotation_euler=(0,0,math.radians(a));guarda(f"{out}/{id}_{a:+d}.png");print("F",id,a,W,H,round(time.time()-t,1),flush=True)
    json.dump(dict(box=bb,pp=ppbu,w=W,h=H),open(f"{out}/{id}.json","w"))
PPF=200;NS=24;NI=8
ABS=[0,.05,.1,.17,.25,.34,.44,.56,.7,.86,1.04,1.24,1.5];SONS=[-1.2,-.9,-.6,-.3,0,.3,.6,.9,1.2];REDS=[0,.5,1.]
def cs(i):return -.10+1.15*i/(NS-1)
def hace_ojos(ids,out,spp=48):
    """bola con la sombra del párpado (blanco), brillo suelto y párpados de cada país"""
    limpia();motor(100,100,spp,False,.35);luz();raiz=vacio("raiz");g=vacio("cara",raiz);g.rotation_euler=(math.pi/2,0,0);g.location=(0,0,0)
    bl=m_liso("blanco",(.93,.91,.87),.30,0.);mp=m_liso("parp",(.5,.5,.5),.36,.55);k=Cara("c",g,R_OJO,0,BY,BW,mp,cejas=False);L=1.25
    for q in k.mb.values():q.hide_render=True
    for q in (k.ojos[0],k.sup[0],k.inf[0]):q.hide_render=True
    o,a,b=k.ojos[1],k.sup[1],k.inf[1];o.parent.location=(0,0,0);o.data.materials.clear();o.data.materials.append(bl);cam(PPF,[-L,-L,L,L])
    # 1) bola blanca con sombra de párpado
    def ver(q,v):q.visible_camera=v
    ver(a,False);ver(b,False);b.rotation_euler=(2.62,0,0)
    for i in range(0,NS):a.rotation_euler=(-2.62+cs(i)*1.45,0,0);guarda(f"{out}/bola_{i:02d}.png")
    # 2) solo el brillo: bola negra con barniz
    ng=m_liso("negro",(0,0,0),.03,1.);o.data.materials.clear();o.data.materials.append(ng);a.hide_render=b.hide_render=True;guarda(f"{out}/brillo.png");a.hide_render=b.hide_render=False
    # 3) párpados: la bola recorta (holdout) y no se ve
    ver(a,True);ver(b,True);o.is_holdout=True;bs=[n for n in mp.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0].inputs["Base Color"]
    for id in ids:
        for lado,col in zip("id",piel(id)):
            bs.default_value=(*col,1);b.hide_render=True;a.hide_render=False
            for i in range(NS):a.rotation_euler=(-2.62+cs(i)*1.45,0,0);guarda(f"{out}/{id}_s{lado}{i:02d}.png")
            a.hide_render=True;b.hide_render=False
            for i in range(NI):b.rotation_euler=(2.62-1.1*i/(NI-1),0,0);guarda(f"{out}/{id}_i{lado}{i}.png")
        print("F ojos",id,flush=True)
def hace_boca(out,parte=0,de=1,spp=40):
    limpia();motor(100,100,spp,False,.35);luz();raiz=vacio("raiz");g=vacio("cara",raiz);g.rotation_euler=(math.pi/2,0,0);k=Cara("c",g,R_OJO,SEP,0,BW,m_liso("p",(.5,.5,.5)))
    for q in [*k.ojos,*k.sup,*k.inf,*k.cj]:q.hide_render=True
    cam(PPF,[-1.35,-1.35,1.35,.95]);n=0
    for r,red in enumerate(REDS):
        for i,ab in enumerate(ABS):
            if r and i<2:continue
            for j,son in enumerate(SONS):
                n+=1
                if n%de!=parte:continue
                k.pon_boca(dict(ab=ab,son=son*(1-.6*red),red=red));guarda(f"{out}/b{r}_{i:02d}_{j}.png")
    print("F bocas",n,flush=True)
def hace_ceja(out,spp=64):
    limpia();motor(100,100,spp,False,.35);luz();raiz=vacio("raiz");g=vacio("cara",raiz);g.rotation_euler=(math.pi/2,0,0);k=Cara("c",g,R_OJO,SEP,0,BW,m_liso("p",(.5,.5,.5)))
    for q in [*k.ojos,*k.sup,*k.inf,*k.mb.values(),k.cj[0]]:q.hide_render=True
    k.cj[1].parent.location=(0,0,0);k.cj[1].location=(0,0,0);cam(PPF,[-.8,-.4,.8,.4]);guarda(f"{out}/ceja.png")
if __name__=="__main__":
    a=sys.argv
    if a[1]=="cuerpo":hace_cuerpo(a[2],[int(q) for q in a[3].split(",")],a[4],int(a[5]),int(a[6]))
    if a[1]=="ojos":hace_ojos(a[2].split(","),a[3])
    if a[1]=="boca":hace_boca(a[2],int(a[3]),int(a[4]))
    if a[1]=="ceja":hace_ceja(a[2])
