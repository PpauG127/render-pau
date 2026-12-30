"""Decorados de «El robo del siglo»: python sets.py out W spp tunel|puerta|abierta|vacia ..."""
from cine import *;from cine import _uvs;import sys,time
def caja(n,x,y,z,w,d,h,mt,bis=.03,rot=(0,0,0)):
    import bmesh
    m=bpy.data.meshes.new(n);b=bmesh.new();bmesh.ops.create_cube(b,size=1);[setattr(v,"co",Vector((v.co.x*w,v.co.y*d,v.co.z*h))) for v in b.verts]
    if bis:bmesh.ops.bevel(b,geom=b.edges[:],offset=min(bis,w*.3,d*.3,h*.3),segments=3,affect="EDGES",profile=.5)
    b.to_mesh(m);b.free();o=obj(n,m,mt);o.location=(x,y,z);o.rotation_euler=rot;return o
def cil(n,r,h,mt,loc,rot=(0,0,0),bis=.03,seg=96):
    import bmesh
    m=bpy.data.meshes.new(n);b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=h)
    if bis:bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and any(len(f.verts)>4 for f in e.link_faces)],offset=bis,segments=3,affect="EDGES",profile=.5)
    b.to_mesh(m);b.free();m.polygons.foreach_set("use_smooth",[len(p.vertices)<5 for p in m.polygons]);o=obj(n,m,mt);o.location=loc;o.rotation_euler=rot;return o
def m_horm(n="horm",c=(.23,.24,.26),e=1.4,rug=.7):
    m=bpy.data.materials.new(n);t=N(m);a=t.ruido(e,8,rough=.65);b=t.ruido(9.,6);col=t.mix(a.outputs[0],tuple(q*.55 for q in c),tuple(q*1.45 for q in c));t.bsdf(base=col,rug=rug,nor=t.bump(b.outputs[0],.25,.02,t.bump(a.outputs[0],.3,.05)));return m
def m_metal(n,c=(.55,.57,.60),rug=.28):
    m=bpy.data.materials.new(n);t=N(m);a=t.ruido(3.,6);r=t.n("ShaderNodeMapRange");r.inputs[3].default_value=rug*.7;r.inputs[4].default_value=rug*1.7;t.l(a.outputs[0],r.inputs[0]);b=t.ruido(40.,3);t.bsdf(base=c,met=1.,rug=r.outputs[0],nor=t.bump(b.outputs[0],.06,.005));return m
def area(loc,a,f,col,tx,ty):
    l=bpy.data.lights.new("a","AREA");l.shape="RECTANGLE";l.size=tx;l.size_y=ty;l.energy=f;l.color=col;o=bpy.data.objects.new("a",l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_mode="QUATERNION";o.rotation_quaternion=(Vector(loc)-Vector(a)).to_track_quat("Z","Y");return o
def punto(loc,f,col,r=.2):
    l=bpy.data.lights.new("p","POINT");l.energy=f;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new("p",l);bpy.context.scene.collection.objects.link(o);o.location=loc;return o
def emi(n,c,f):
    m=bpy.data.materials.new(n);t=N(m);e=t.n("ShaderNodeEmission");e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=f;o=t.n("ShaderNodeOutputMaterial");t.l(e.outputs[0],o.inputs[0]);return m
def lingotes(cx,cy,nx,ny,nz,mt,ang=0,rng=None):
    V=[];F=[];w,d,h=.62,.27,.17;q=.045
    P=np.array([[-w/2,-d/2,0],[w/2,-d/2,0],[w/2,d/2,0],[-w/2,d/2,0],[-w/2+q,-d/2+q,h],[w/2-q,-d/2+q,h],[w/2-q,d/2-q,h],[-w/2+q,d/2-q,h]]);Q=np.array([[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    for k in range(nz):
        for i in range(nx-(k%2)*0):
            for j in range(ny):
                if nz>1 and k==nz-1 and rng.random()<.35:continue
                p=P.copy();a=rng.normal(0,.025);c_,s_=math.cos(a),math.sin(a);p[:,:2]=p[:,:2]@np.array([[c_,s_],[-s_,c_]]);p+=[(i-(nx-1)/2)*(w+.03),(j-(ny-1)/2)*(d+.03),k*(h+.004)];V.append(p);F.append(Q+8*(len(V)-1))
    o=obj("ling",mesh("ling",np.concatenate(V),np.concatenate(F),suave=False),mt);o.location=(cx,cy,0);o.rotation_euler=(0,0,ang);md=o.modifiers.new("b","BEVEL");md.width=.014;md.segments=2;return o
def pasillo(W=13.,H=7.4,L=26.):
    h=m_horm();s=m_horm("suelo",(.16,.17,.19),.8,.18);m=m_metal("marco",(.36,.38,.42),.35);caja("s",0,L/2-6,-.25,W,L+12,.5,s,0);caja("t",0,L/2-6,H+.25,W,L+12,.5,h,0)
    for k in(-1,1):
        caja("p",k*(W/2+.25),L/2-6,H/2,.5,L+12,H,h,0)
        for y in np.arange(-3,L,4.4):caja("col",k*(W/2-.18),y,H/2,.55,.7,H,m,.06)
        caja("zoc",k*(W/2-.12),L/2-6,.5,.3,L+12,1.,m,.04)
    lu=emi("tubo",(.78,.90,1.),9.)
    for y in np.arange(-1,L-1,4.4):caja("vig",0,y+2.2,H-.12,W,.5,.35,m,.05);caja("tub",0,y,H-.12,4.6,.28,.12,lu,.04);area((0,y,H-.25),(0,y,0),150,(.80,.91,1.),4.6,.5)
    return L
def puerta(L,ab=0.):
    a=m_metal("acero",(.62,.64,.67),.22);b=m_metal("bronce",(.72,.44,.16),.25);d=m_metal("oscuro",(.12,.13,.15),.35);z=3.55;y=L-1.2;h=m_horm("muro",(.27,.28,.31),1.1)
    # muro con hueco redondo
    n=128;A=np.linspace(0,2*np.pi,n,endpoint=False);R=3.05;ci=np.stack([np.cos(A)*R,np.full(n,y),z+np.sin(A)*R],-1);k=8./np.maximum(np.abs(np.cos(A)),np.abs(np.sin(A)));ex=np.stack([np.cos(A)*k,np.full(n,y),z+np.sin(A)*k],-1);i=np.arange(n);obj("muro",mesh("muro",np.concatenate([ci,ex]),np.stack([i,(i+1)%n,(i+1)%n+n,i+n],-1),suave=False),h)
    for r0,g in((3.25,.30),(3.02,.16)):
        cu=bpy.data.curves.new("aro","CURVE");cu.dimensions="3D";cu.bevel_depth=g;cu.bevel_resolution=6;sp=cu.splines.new("POLY");sp.points.add(n-1);sp.use_cyclic_u=True
        for p,t in zip(sp.points,A):p.co=(math.cos(t)*r0,y-.1,z+math.sin(t)*r0,1)
        o=bpy.data.objects.new("aro",cu);bpy.context.scene.collection.objects.link(o);cu.materials.append(a if r0>3.1 else b)
    for t in np.linspace(0,2*np.pi,24,endpoint=False):cil("rem",.13,.2,d,(math.cos(t)*3.25,y-.38,z+math.sin(t)*3.25),(math.pi/2,0,0),.03,24)
    raiz=vacio("hoja");raiz.location=(-3.1,y-.15,z)
    def h_(o):o.parent=raiz;o.location=Vector(o.location)-Vector((-3.1,y-.15,z));return o
    rx=(math.pi/2,0,0);h_(cil("hoja",2.92,1.1,a,(0,y+.1,z),rx,.10,160));h_(cil("d2",2.45,.25,d,(0,y-.55,z),rx,.05,160));h_(cil("d3",2.25,.35,a,(0,y-.62,z),rx,.07,160));h_(cil("d4",1.15,.3,b,(0,y-.88,z),rx,.06,96));h_(cil("eje",.36,.7,a,(0,y-1.15,z),rx,.06,48))
    for t in np.linspace(0,2*np.pi,5,endpoint=False)+.3:h_(cil("rad",.085,1.6,b,(math.cos(t)*.8,y-1.35,z+math.sin(t)*.8),(0,math.pi/2-t,0),.02,24));h_(cil("pomo",.17,.42,a,(math.cos(t)*1.66,y-1.45,z+math.sin(t)*1.66),rx,.05,32))
    for t in np.linspace(0,2*np.pi,16,endpoint=False):h_(cil("per",.15,.3,b,(math.cos(t)*1.85,y-.86,z+math.sin(t)*1.85),rx,.04,32));h_(cil("pist",.19,.7,a,(math.cos(t)*2.72,y-.45,z+math.sin(t)*2.72),(0,math.pi/2-t,0),.04,32))
    raiz.rotation_euler=(0,0,-math.radians(ab));return y,z
def tunel():
    n=72;m=130;A=np.linspace(0,2*np.pi,n,endpoint=False);Y=np.linspace(-7,42,m);rng=np.random.default_rng(3);g=cv2.GaussianBlur(np.tile(rng.normal(size=(m,n)),(1,3)).astype(np.float32),(0,0),2.2)[:,n:2*n];g/=g.std();g2=np.tile(rng.normal(size=(m,n)),(1,3)).astype(np.float32);g2=cv2.GaussianBlur(g2,(0,0),.9)[:,n:2*n];g2/=g2.std();V=[]
    for j,y in enumerate(Y):
        r=5.1+.34*g[j]+.13*g2[j];cx=1.6*math.sin(max(0,y-6)*.075)**2*(1 if y>6 else 0);z=3.1+np.sin(A)*r*.86;x=cx+np.cos(A)*r*1.12;z=np.maximum(z,-.05+.10*g2[j]);V.append(np.stack([x,np.full(n,y),z],-1))
    i=np.arange(n);F=np.concatenate([np.stack([j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n],-1) for j in range(m-1)]);mt=bpy.data.materials.new("roca");t=N(mt);a=t.ruido(.9,9,rough=.65);b=t.ruido(5.,8,rough=.7);t.bsdf(base=t.mix(a.outputs[0],(.055,.032,.018),(.30,.18,.10)),rug=.86,nor=t.bump(b.outputs[0],.7,.10,t.bump(a.outputs[0],.6,.25)));obj("tun",mesh("tun",np.concatenate(V),F),mt)
    ma=bpy.data.materials.new("madera");t=N(ma);a=t.ruido(1.4,7);t.bsdf(base=t.mix(a.outputs[0],(.16,.08,.03),(.40,.23,.10)),rug=.7,nor=t.bump(a.outputs[0],.4,.05));hi=m_metal("hierro",(.30,.28,.27),.5);la=emi("lamp",(1.,.66,.28),26.)
    for y in np.arange(1.,38,5.2):
        cx=1.6*math.sin(max(0,y-6)*.075)**2*(1 if y>6 else 0)
        for k in(-1,1):caja("pos",cx+k*4.35,y,2.8,.55,.6,5.9,ma,.05,(0,k*.05,0))
        caja("din",cx,y,5.85,9.7,.65,.6,ma,.05);cil("casq",.30,.34,hi,(cx,y-.1,5.35),(0,0,0),.03,32);obj("bom",mesh("b",*_uvs(.24,24,16)),la).location=(cx,y-.1,5.12);punto((cx,y-.25,4.95),330,(1.,.62,.28),.22)
    caja('fin',1.2,40.5,3,16,1,12,mt,0)
    for k in(-.75,.75):caja("rail",k,16,.13,.12,44,.16,hi,.02)
    for y in np.arange(-6,38,1.1):caja("trav",0,y,.03,2.5,.35,.12,ma,.03)
def hace(n,out,W,spp):
    limpia();motor(W,W*9//16,spp,False,.35,"AgX - Medium High Contrast");bpy.context.scene.cycles.max_bounces=8;bpy.context.scene.cycles.diffuse_bounces=4;cielo((.01,.013,.02),1.,False);rng=np.random.default_rng(5);oro=m_metal("oro",(1.,.62,.12),.20)
    cm=camara("cam",26);bpy.context.scene.camera=cm
    if n=="tunel":tunel();area((0,-6,5),(0,6,2),420,(1.,.80,.55),5,3);mira(cm,(0,-5.6,2.9),(.25,8,2.75))
    if n in("puerta","abierta","oro"):
        L=pasillo();y,z=puerta(L,0 if n=="puerta" else 104);area((0,L-9,6.8),(0,L-1,3.4),900 if n=="puerta" else 230,(.95,.97,1.),5,2)
        if n!="puerta":
            q=.26 if n=="oro" else .8
            caja("fs",0,y+5,-.1,16,10,.4,m_horm("s2",(.2,.15,.08)),0);caja("ff",0,y+9.5,4,18,.4,10,m_horm("f2",(.25,.18,.08)),0)
            if n=='oro':
                for i,x in enumerate(np.linspace(-3.2,3.2,5)):lingotes(x,y+3.3+(i%2)*1.2,2,5,int(11+5*abs(math.sin(i*1.7+1))),oro,rng=rng)
                lingotes(0,y+6.6,9,4,24,oro,rng=rng)
            punto((0,y+2.0,5.6),2600*q,(1.,.62,.18),.8);punto((-2.5,y+5,6),1600*q,(1.,.60,.15),.8);punto((2.5,y+5,6),1600*q,(1.,.60,.15),.8);area((0,y+.6,3.6),(0,0,1.4),1500*q,(1.,.58,.16),5,5)
        mira(cm,(0,L-17.2,2.9),(0,L,3.25))
    if n=="vacia":
        h=m_horm("h",(.24,.25,.27),1.2);s=m_horm("s",(.17,.175,.19),.8,.2);m=m_metal("est",(.34,.36,.40),.35);caja("s",0,8,-.25,18,30,.5,s,0);caja("t",0,8,7.6,18,30,.5,h,0);caja("f",0,17,3.7,18,.5,8,h,0)
        for k in(-1,1):
            caja("p",k*9,8,3.7,.5,30,8,h,0)
            for y in(3.,8.,13.):
                for z in(.5,2.2,3.9,5.6):caja("bal",k*7.3,y,z,2.6,4.2,.14,m,.03)
                for a in(-2.,2.):
                    for b in(-1.2,1.2):caja("mon",k*7.3+b,y+a,3.,.14,.14,6.2,m,.03)
        for x in(-3.8,0,3.8):
            for z in(.5,2.2,3.9,5.6):caja("bal",x,15.6,z,3.4,1.8,.14,m,.03)
            for a in(-1.6,1.6):caja("mon",x+a,14.8,3.,.14,.14,6.2,m,.03)
        cil("ped",.75,1.5,m_metal("pd",(.5,.5,.53),.3),(0,8.6,.75),(0,0,0),.06);pa=m_liso("papel",(.92,.88,.76),.8);o=caja("pap",0,8.35,2.02,.80,.03,1.02,pa,0,(-.28,0,.10));foco("sp",(0,6.4,7.2),(0,8.6,1.6),5200,(1.,.93,.78),.25,46,.6);area((0,6,7.2),(0,8,0),1500,(.72,.84,1.),12,8);area((0,-4,6),(0,8,2),500,(.8,.88,1.),8,3)
        for g,(x,y) in enumerate([(-2.6,10.2),(3.1,9.0)]):lingotes(x,y,1,1,1,oro,ang=.5+g,rng=np.random.default_rng(11+g))
        mira(cm,(0,-2.4,2.9),(0,9,2.75))
    s=bpy.context.scene;s.render.image_settings.color_mode="RGB";s.render.filepath=f"{out}/{n}.png";bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv
    for n in a[4:]:t=time.time();hace(n,a[1],int(a[2]),int(a[3]));print("F set",n,round(time.time()-t),flush=True)
