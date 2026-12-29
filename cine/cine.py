"""Decorados, materiales y personajes en Blender (bpy). Todo original."""
import bpy,math,numpy as np,os
from mathutils import Vector,Matrix,Quaternion
from geo3d import *
def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def img(n,color=True):
    p=n if n.startswith("/") else B+n;i=bpy.data.images.get(os.path.basename(p)) or bpy.data.images.load(p);i.colorspace_settings.name="sRGB" if color else "Non-Color";return i
def mesh(n,V,F,uvs={},suave=True):
    m=bpy.data.meshes.new(n);V=np.asarray(V,np.float32);F=np.asarray(F,np.int32);k=F.shape[1];m.vertices.add(len(V));m.vertices.foreach_set("co",V.ravel());m.loops.add(F.size);m.loops.foreach_set("vertex_index",F.ravel());m.polygons.add(len(F));m.polygons.foreach_set("loop_start",np.arange(0,F.size,k,dtype=np.int32));m.update(calc_edges=True)
    for a,u in uvs.items():l=m.uv_layers.new(name=a);l.data.foreach_set("uv",np.asarray(u,np.float32)[F.ravel()].ravel())
    if suave:m.polygons.foreach_set("use_smooth",np.ones(len(F),bool))
    m.validate();return m
def obj(n,m,mat=None,padre=None):
    o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o)
    if mat:o.data.materials.append(mat)
    if padre:o.parent=padre
    return o
def vacio(n,padre=None):
    o=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(o);o.parent=padre;return o
# ---------- nodos ----------
class N:
    def __init__(s,mat):s.m=mat;mat.use_nodes=True;s.t=mat.node_tree;s.t.nodes.clear()
    def n(s,ty,**k):
        x=s.t.nodes.new(ty)
        for a,b in k.items():setattr(x,a,b)
        return x
    def l(s,a,b):s.t.links.new(a,b)
    def tex(s,im,uv=None,color=True,ext="REPEAT",interp="Linear"):
        x=s.n("ShaderNodeTexImage",image=img(im,color),extension=ext,interpolation=interp)
        if uv:s.l(s.n("ShaderNodeUVMap",uv_map=uv).outputs[0],x.inputs[0])
        return x
    def mat(s,op,a,b=None,cl=False):
        x=s.n("ShaderNodeMath",operation=op,use_clamp=cl)
        for i,q in enumerate((a,b)):
            if q is None:continue
            if hasattr(q,"links") or hasattr(q,"is_linked"):s.l(q,x.inputs[i])
            else:x.inputs[i].default_value=q
        return x.outputs[0]
    def mix(s,f,a,b,t="MIX"):
        x=s.n("ShaderNodeMix",data_type="RGBA",blend_type=t)
        for i,q in((0,f),(6,a),(7,b)):
            if hasattr(q,"is_linked"):s.l(q,x.inputs[i])
            else:x.inputs[i].default_value=q if i==0 else (*q,1) if len(q)==3 else q
        return x.outputs[2]
    def ruido(s,esc,det=6,co="Object",rough=.55):
        x=s.n("ShaderNodeTexNoise");x.inputs["Scale"].default_value=esc;x.inputs["Detail"].default_value=det;x.inputs["Roughness"].default_value=rough;s.l(s.n("ShaderNodeTexCoord").outputs[co],x.inputs["Vector"]);return x
    def bump(s,h,f,dist,prev=None):
        x=s.n("ShaderNodeBump");x.inputs["Strength"].default_value=f;x.inputs["Distance"].default_value=dist;s.l(h,x.inputs["Height"])
        if prev:s.l(prev,x.inputs["Normal"])
        return x.outputs[0]
    def bsdf(s,**k):
        x=s.n("ShaderNodeBsdfPrincipled");o=s.n("ShaderNodeOutputMaterial");s.l(x.outputs[0],o.inputs[0]);s.o=o
        for a,b in k.items():
            a={"base":"Base Color","rug":"Roughness","met":"Metallic","coat":"Coat Weight","coatr":"Coat Roughness","sss":"Subsurface Weight","ior":"IOR","emi":"Emission Color","emif":"Emission Strength","nor":"Normal","alfa":"Alpha","trans":"Transmission Weight"}[a]
            if hasattr(b,"is_linked"):s.l(b,x.inputs[a])
            else:x.inputs[a].default_value=(*b,1) if isinstance(b,tuple) and len(b)==3 else b
        return x
def val(c,g=1.):return tuple(((q/255)**2.2)*g for q in c)
def m_liso(n,col,rug=.4,coat=0.,met=0.,sss=0.,emi=None,emif=0.):
    m=bpy.data.materials.new(n);t=N(m);k=dict(base=col,rug=rug,coat=coat,met=met)
    if sss:k["sss"]=sss
    if emi:k.update(emi=emi,emif=emif)
    t.bsdf(**k);return m
SOLN=[None]
def luces(t,bs,fz=2.6):
    if SOLN[0] is None:return
    a=t.tex("tex/noche.jpg","mundo",False);g=t.n("ShaderNodeNewGeometry");p=t.n("ShaderNodeVectorMath",operation="NORMALIZE");t.l(g.outputs["Position"],p.inputs[0]);d=t.n("ShaderNodeVectorMath",operation="DOT_PRODUCT");t.l(p.outputs[0],d.inputs[0]);d.inputs[1].default_value=SOLN[0];q=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP");q.inputs[1].default_value=.02;q.inputs[2].default_value=-.16;t.l(d.outputs["Value"],q.inputs[0]);k=t.mat("MULTIPLY",t.mat("POWER",a.outputs[0],1.35),q.outputs[0]);t.l(t.mat("MULTIPLY",k,fz),bs.inputs["Emission Strength"]);bs.inputs["Emission Color"].default_value=(1.,.56,.20,1)
def m_esmalte(n,flag,noche=False,fino=60.,mundo=True):
    """bandera esmaltada sobre el relieve: pintura satinada con barniz y grano de piedra"""
    m=bpy.data.materials.new(n);t=N(m);f=t.tex(f"fl/{flag}.png","bandera",ext="EXTEND");sat=t.n("ShaderNodeHueSaturation");sat.inputs["Saturation"].default_value=1.08;sat.inputs["Value"].default_value=.92;t.l(f.outputs[0],sat.inputs["Color"]);col=sat.outputs[0]
    r=t.ruido(fino*.18,5);col=t.mix(.32,col,t.mix(r.outputs[0],(.45,.45,.45),(1.1,1.1,1.1)),"MULTIPLY")
    if mundo:
        a=t.tex("tex/Albedo.jpg","mundo");bw=t.n("ShaderNodeRGBToBW");t.l(a.outputs[0],bw.inputs[0]);rm=t.n("ShaderNodeMapRange");rm.inputs[1].default_value=.02;rm.inputs[2].default_value=.45;rm.inputs[3].default_value=.62;rm.inputs[4].default_value=1.08;t.l(bw.outputs[0],rm.inputs[0]);cb=t.n("ShaderNodeCombineColor")
        for i in range(3):t.l(rm.outputs[0],cb.inputs[i])
        col=t.mix(.75,col,cb.outputs[0],"MULTIPLY")
    nz=t.ruido(fino,8,rough=.6);b=t.bump(nz.outputs[0],.35,.012 if mundo else .03)
    if mundo:e=t.tex("tex/Bump.jpg","mundo",False);b=t.bump(e.outputs[0],.55,.22,b)
    rr=t.n("ShaderNodeMapRange");rr.inputs[3].default_value=.34;rr.inputs[4].default_value=.62;t.l(r.outputs[0],rr.inputs[0]);bs=t.bsdf(base=col,rug=rr.outputs[0],coat=.35,coatr=.18,nor=b)
    if mundo:luces(t,bs)
    return m
def m_tierra(n="tierra",detalle=False):
    m=bpy.data.materials.new(n);t=N(m);a=t.tex("tex/Albedo.jpg","mundo",interp="Cubic");h=t.n("ShaderNodeHueSaturation");h.inputs["Saturation"].default_value=1.12;h.inputs["Value"].default_value=1.5;t.l(a.outputs[0],h.inputs["Color"]);col=h.outputs[0]
    e=t.tex("tex/Bump.jpg","mundo",False,interp="Cubic");nz=t.ruido(26 if not detalle else 3.5,9,rough=.62);b=t.bump(nz.outputs[0],.3,.012 if not detalle else .12)
    if detalle:
        vo=t.n("ShaderNodeTexVoronoi");vo.inputs["Scale"].default_value=5.5;t.l(t.n("ShaderNodeTexCoord").outputs["Object"],vo.inputs["Vector"]);rp=t.n("ShaderNodeValToRGB");q=rp.color_ramp;q.elements[0].color=(.05,.12,.025,1);q.elements[1].color=(.30,.27,.09,1);k=q.elements.new(.45);k.color=(.11,.19,.045,1);k=q.elements.new(.7);k.color=(.19,.24,.07,1);sp=t.n("ShaderNodeSeparateColor");t.l(vo.outputs["Color"],sp.inputs[0]);t.l(sp.outputs[0],rp.inputs[0]);bo=t.ruido(1.1,5);k2=t.n("ShaderNodeMapRange");k2.inputs[1].default_value=.5;k2.inputs[2].default_value=.56;t.l(bo.outputs[0],k2.inputs[0]);campo=t.mix(k2.outputs[0],rp.outputs[0],(.018,.05,.014));col=t.mix(.8,col,campo);b=t.bump(vo.outputs["Distance"],.15,.03,b)
    else:b=t.bump(e.outputs[0],.7,.25,b)
    bs=t.bsdf(base=col,rug=.78,nor=b)
    if not detalle:luces(t,bs)
    return m
def m_oceano(luces=False):
    m=bpy.data.materials.new("oceano");t=N(m);a=t.tex("tex/Albedo.jpg","mundo");col=t.mix(.55,a.outputs[0],(.004,.03,.062));nz=t.ruido(55,7,rough=.6);b=t.bump(nz.outputs[0],.16,.008);t.bsdf(base=col,rug=.2,ior=1.33,nor=b);return m
def m_nubes(mascara=None):
    """nubes reales; se abren alrededor de los protagonistas"""
    m=bpy.data.materials.new("nubes");t=N(m);a=t.tex("tex/Clouds.png","mundo",False);r=t.n("ShaderNodeMapRange");r.inputs[1].default_value=.16;r.inputs[2].default_value=.85;t.l(a.outputs[0],r.inputs[0]);k=r.outputs[0]
    for c,r0,r1 in mascara or []:
        g=t.n("ShaderNodeNewGeometry");d=t.n("ShaderNodeVectorMath",operation="DISTANCE");t.l(g.outputs["Position"],d.inputs[0]);d.inputs[1].default_value=c;q=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP");q.inputs[1].default_value=r0;q.inputs[2].default_value=r1;t.l(d.outputs["Value"],q.inputs[0]);k=t.mat("MULTIPLY",k,q.outputs[0])
    d=t.n("ShaderNodeBsdfDiffuse");d.inputs[0].default_value=(.95,.95,.95,1);tl=t.n("ShaderNodeBsdfTranslucent");tl.inputs[0].default_value=(.9,.92,.95,1);s=t.n("ShaderNodeMixShader");s.inputs[0].default_value=.35;t.l(d.outputs[0],s.inputs[1]);t.l(tl.outputs[0],s.inputs[2]);tp=t.n("ShaderNodeBsdfTransparent");x=t.n("ShaderNodeMixShader");t.l(k,x.inputs[0]);t.l(tp.outputs[0],x.inputs[1]);t.l(s.outputs[0],x.inputs[2]);o=t.n("ShaderNodeOutputMaterial");t.l(x.outputs[0],o.inputs[0]);return m
def m_aire(sol,fuerza=1.):
    """halo de la atmósfera: brilla en el borde y del lado del sol"""
    m=bpy.data.materials.new("aire");t=N(m);g=t.n("ShaderNodeNewGeometry");dt=t.n("ShaderNodeVectorMath",operation="DOT_PRODUCT");t.l(g.outputs["Normal"],dt.inputs[0]);t.l(g.outputs["Incoming"],dt.inputs[1]);k=t.mat("ABSOLUTE",dt.outputs["Value"]);borde=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHERSTEP");borde.inputs[1].default_value=.03;borde.inputs[2].default_value=.34;borde.inputs[3].default_value=0;borde.inputs[4].default_value=1;t.l(k,borde.inputs[0]);cae=t.n("ShaderNodeMapRange");cae.interpolation_type='SMOOTHERSTEP';cae.inputs[1].default_value=.325;cae.inputs[2].default_value=.47;cae.inputs[3].default_value=1;cae.inputs[4].default_value=.0;t.l(k,cae.inputs[0]);lim=t.mat("MULTIPLY",borde.outputs[0],cae.outputs[0])
    ds=t.n("ShaderNodeVectorMath",operation="DOT_PRODUCT");pn=t.n("ShaderNodeVectorMath",operation="NORMALIZE");t.l(g.outputs["Position"],pn.inputs[0]);t.l(pn.outputs[0],ds.inputs[0]);ds.inputs[1].default_value=sol;lu=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP");lu.inputs[1].default_value=-.25;lu.inputs[2].default_value=.55;t.l(ds.outputs["Value"],lu.inputs[0]);f=t.mat("MULTIPLY",lim,lu.outputs[0]);em=t.n("ShaderNodeEmission");c=t.mix(lu.outputs[0],(1.,.36,.12),(.16,.42,1.));t.l(c,em.inputs[0]);t.l(t.mat("MULTIPLY",f,1.25*fuerza),em.inputs[1]);tp=t.n("ShaderNodeBsdfTransparent");ad=t.n("ShaderNodeAddShader");t.l(em.outputs[0],ad.inputs[0]);t.l(tp.outputs[0],ad.inputs[1]);o=t.n("ShaderNodeOutputMaterial");t.l(ad.outputs[0],o.inputs[0]);return m
def esfera(n,R,mat,nu=512,nv=256,r2=None):
    u,v=np.meshgrid(np.linspace(-180,180,nu+1),np.linspace(-90,90,nv+1));P=xyz(u.ravel(),v.ravel())*R;i=np.arange((nu+1)*nv).reshape(nv,nu+1)[:,:-1].ravel();F=np.stack([i,i+1,i+nu+2,i+nu+1],-1);return obj(n,mesh(n,P,F,{"mundo":np.stack([(u.ravel()+180)/360,(v.ravel()+90)/180],-1)}),mat)
def pais(n,D,nom,c,modo,mat,padre=None,**k):
    d=losa(D[nom],c,modo,**k);o=obj(n,mesh(n,d["v"],d["f"],{"bandera":d["uv1"],"mundo":d["uv2"]}),mat,padre);o["b"]=[float(q) for q in d["b"]];return o
# ---------- cara en 3D ----------
def _uvs(r,nu=48,nv=32,v0=0,v1=math.pi,cas=None):
    u,v=np.meshgrid(np.linspace(0,2*math.pi,nu+1),np.linspace(v0,v1,nv+1));P=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],-1).reshape(-1,3)*r;i=np.arange((nu+1)*nv).reshape(nv,nu+1)[:,:-1].ravel();return P,np.stack([i,i+nu+1,i+nu+2,i+1],-1)
def m_ojo(iris):
    m=bpy.data.materials.new("ojo");t=N(m);co=t.n("ShaderNodeTexCoord");nm=t.n("ShaderNodeVectorMath",operation="NORMALIZE");t.l(co.outputs["Object"],nm.inputs[0]);s=t.n("ShaderNodeSeparateXYZ");t.l(nm.outputs[0],s.inputs[0]);an=t.mat("ARCCOSINE",s.outputs[2]);r=t.n("ShaderNodeValToRGB");q=r.color_ramp;q.interpolation="LINEAR";E=q.elements;E[0].position=0;E[0].color=(.002,.002,.003,1);E[1].position=1;E[1].color=(.93,.90,.86,1)
    for p,c in((.108,(.002,.002,.003)),(.118,tuple(x*.55 for x in iris)),(.165,iris),(.205,tuple(min(1,x*1.7) for x in iris)),(.222,tuple(x*.12 for x in iris)),(.236,(.90,.87,.83))):e=E.new(p);e.color=(*c,1)
    t.l(t.mat("DIVIDE",an,math.pi),r.inputs[0]);fib=t.ruido(24,4);col=t.mix(.18,r.outputs[0],t.mix(fib.outputs[0],(.5,.5,.5),(1.3,1.3,1.3)),"MULTIPLY");t.bsdf(base=col,rug=.22,coat=1.,coatr=.02,sss=0.);return m
class Cara:
    """ojos de verdad (esfera + párpados), cejas y boca modelada. Local: x derecha, y arriba, z hacia quien mira."""
    def __init__(s,n,padre,r,sep,boca_y,boca_w,piel,iris=(.10,.045,.015),ceja=(.015,.012,.012),curva=None,cejas=True,hund=.35):
        s.n=n;s.g=vacio(n,padre);s.r=r;s.sep=sep;s.by=boca_y;s.bw=boca_w;s.curva=curva;s.hund=hund;mo=m_ojo(iris);s.ojos=[];s.sup=[];s.inf=[];s.cj=[];mc=m_liso(n+"ceja",ceja,.55,.2)
        for k in(-1,1):
            z0=r*(.5-hund)-s.cae(k*sep,0);b=vacio(f"{n}o{k}",s.g);b.location=(k*sep,0,z0);o=obj(f"{n}ojo{k}",mesh("ojo",*_uvs(r)),mo,b);s.ojos.append(o)
            for li,rr in((s.sup,1.065),(s.inf,1.05)): # casquete: media esfera que gira sobre x
                P,F=_uvs(r*rr,48,20,0,math.pi/2);P2=np.concatenate([P,P*(1.0/rr*1.0)]);F2=np.concatenate([F,F[:,::-1]+len(P)]);nu=49;a=np.arange(20*nu,20*nu+48);F2=np.concatenate([F2,np.stack([a,a+len(P),a+len(P)+1,a+1],-1)]);p=obj(f"{n}parp",mesh("parp",P2,F2),piel,b);li.append(p)
            if cejas:
                w=r*1.5;x=np.linspace(-1,1,25);nu=14;V=[];F=[]
                for i,q in enumerate(x):
                    g=r*.17*(1-abs(q)**3.2*.75);cx=np.array([q*w/2,-(q**2)*r*.13,0]);a=np.linspace(0,2*math.pi,nu,endpoint=False);V+=[cx+np.array([0,math.cos(j)*g,math.sin(j)*g*.8]) for j in a]
                for i in range(24):F+=[[i*nu+j,(i+1)*nu+j,(i+1)*nu+(j+1)%nu,i*nu+(j+1)%nu] for j in range(nu)]
                c0=len(V);V+=[np.array([-w/2,-r*.13,0]),np.array([w/2,-r*.13,0])];F+=[[c0,j,(j+1)%nu,c0] for j in range(nu)]+[[c0+1,24*nu+(j+1)%nu,24*nu+j,c0+1] for j in range(nu)];F=[f for f in F];q=mesh("ceja",V,np.array([f if f[0]!=f[3] else f for f in F]));s.cj.append(obj(f"{n}ceja{k}",q,mc,b))
            else:s.cj.append(None)
        s.mb={}
        for a,mt in(("hueco",m_liso(n+"hueco",(.035,.004,.006),.5,.3)),("lengua",m_liso(n+"lengua",(.55,.07,.08),.35,.6)),("dsup",m_liso(n+"diente",(.86,.83,.76),.22,.8)),("dinf",m_liso(n+"diente2",(.80,.76,.68),.25,.8)),("labio",m_liso(n+"labio",(.02,.012,.014),.38,.5))):
            V,F=s.boca(0,0,1,0)[a];s.mb[a]=obj(n+a,mesh(n+a,V,F),mt,s.g)
        s.est={}
    def cae(s,x,y):return s.curva-math.sqrt(max(0,s.curva**2-x*x-y*y)) if s.curva else 0
    def boca(s,ab,son,an,red,torc=0.):
        """ab apertura 0..1, son sonrisa -1..1, an ancho, red redondez"""
        M=41;x=np.linspace(-1,1,M);w=s.bw/2*an*(1-.45*red);h=s.bw*.5*ab;ex=2.+.0*red;pf=np.sqrt(np.clip(1-np.abs(x)**ex,0,1));cur=s.bw*.20*son*(x**2-.35)+torc*x*s.bw*.09;up=cur+pf*h*(.30+.25*red)*(1-.35*max(0,son));lo=cur-pf*h*(.70-.1*red)-pf*s.bw*.012;X=x*w;R=6;out={}
        def z(px,py,d):return np.array([d-s.cae(a,b+s.by) for a,b in zip(np.ravel(px),np.ravel(py))])
        def banda(a,b,d,bul=0):
            q=np.linspace(0,1,R)[:,None];Y=a[None]*(1-q)+b[None]*q;XX=np.repeat(X[None],R,0);Z=z(XX,Y,d)+(bul*np.sin(np.pi*np.repeat(q,M,1))).ravel()*np.clip((np.repeat((a-b)[None],R,0)).ravel()/(s.bw*.1),0,1);V=np.stack([XX.ravel(),Y.ravel()+s.by,Z],-1);i=np.arange(M*(R-1)).reshape(R-1,M)[:,:-1].ravel();return V,np.stack([i,i+M,i+M+1,i+1],-1)
        b0=s.bw*.03;out["hueco"]=banda(up,lo,b0);H=up-lo;th=np.minimum(H,s.bw*.16*np.clip(pf*1.4,0,1));out["dsup"]=banda(up,up-th*np.clip(ab*3,0,1),b0+s.bw*.012,s.bw*.035);tl=np.minimum(np.maximum(0,H-s.bw*.24),s.bw*.09*pf);out["dinf"]=banda(lo+tl,lo,b0+s.bw*.010,s.bw*.02)
        hl=np.clip((H-s.bw*.1)*.55,0,None)*np.clip(1-(np.abs(x)/.82)**2,0,1)**.8;out["lengua"]=banda(lo+tl*.6+hl,lo,b0+s.bw*.006,s.bw*.05)
        P=np.concatenate([np.stack([X,up],-1),np.stack([X,lo],-1)[::-1][1:-1]]);n=len(P);nu=10;g=s.bw*(.034 if ab>.02 else .034);T=np.roll(P,-1,0)-np.roll(P,1,0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;No=np.stack([T[:,1],-T[:,0]],-1);A=np.linspace(0,2*np.pi,nu,endpoint=False);Z=z(P[:,0],P[:,1],b0+s.bw*.008);V=np.stack([np.stack([P[:,0]+No[:,0]*np.cos(a)*g,P[:,1]+No[:,1]*np.cos(a)*g+s.by,Z+np.sin(a)*g],-1) for a in A],1).reshape(-1,3);I=np.arange(n);F=np.concatenate([np.stack([I*nu+j,((I+1)%n)*nu+j,((I+1)%n)*nu+(j+1)%nu,I*nu+(j+1)%nu],-1) for j in range(nu)]);out["labio"]=(V,F);return out
    def pon_boca(s,e):
        for a,(V,F) in s.boca(e.get("ab",0),e.get("son",0),e.get("an",1),e.get("red",0),e.get("torc",0)).items():m=s.mb[a].data;m.vertices.foreach_set("co",V.astype(np.float32).ravel());m.update()
    def pose(s,e,f=None):
        """mira (x,y) en rad, cierra 0..1 párpado sup, sube 0..1 inferior, ceja alto (r) y giro"""
        mx,my=e.get("mira",(0,0));cs=e.get("cierra",.12);ci=e.get("sube",.05);ch=e.get("ceja",0.);cg=e.get("enfado",0.)
        for i,k in enumerate((-1,1)):
            as_=e.get("asim",0)*k;o=s.ojos[i];o.rotation_euler=(-my,mx,0);p=s.sup[i];q=s.inf[i];p.rotation_euler=(-2.62+max(0,min(1.05,cs+as_*.4))*1.45,0,-k*cg*.55);q.rotation_euler=(2.62-ci*1.05,0,0);L=[(o,"rotation_euler"),(p,"rotation_euler"),(q,"rotation_euler")]
            c=s.cj[i]
            if c:c.location=(k*s.r*.02,s.r*(1.16+ch*.42-cs*.30+as_*.35),s.r*.55);c.rotation_euler=(0,k*.18,k*cg*.62);L+=[(c,"location"),(c,"rotation_euler")]
            if f is not None:
                for a,b in L:a.keyframe_insert(b,frame=f)
def sol(n,dir_,fuerza,col,ang=.6):
    l=bpy.data.lights.new(n,"SUN");l.energy=fuerza;l.color=col;l.angle=math.radians(ang);o=bpy.data.objects.new(n,l);bpy.context.scene.collection.objects.link(o);o.rotation_mode="QUATERNION";o.rotation_quaternion=Vector(dir_).to_track_quat("Z","Y");return o
def foco(n,loc,a,fuerza,col,tam=1.,ang=None,blend=.4):
    l=bpy.data.lights.new(n,"SPOT" if ang else "AREA");l.energy=fuerza;l.color=col
    if ang:l.spot_size=math.radians(ang);l.spot_blend=blend;l.shadow_soft_size=tam
    else:l.size=tam
    o=bpy.data.objects.new(n,l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_mode="QUATERNION";o.rotation_quaternion=(Vector(loc)-Vector(a)).to_track_quat("Z","Y");return o
def camara(n="cam",lente=35):
    c=bpy.data.cameras.new(n);c.lens=lente;c.clip_start=.001;c.clip_end=2000;o=bpy.data.objects.new(n,c);bpy.context.scene.collection.objects.link(o);o.rotation_mode="QUATERNION";return o
def mira(o,p,a,arriba=(0,0,1),rol=0.):
    p,a,u=Vector(p),Vector(a),Vector(arriba);z=(p-a).normalized();x=u.cross(z).normalized();y=z.cross(x);R=Matrix((x,y,z)).transposed()@Matrix.Rotation(rol,3,"Z");o.location=p;o.rotation_quaternion=R.to_quaternion()
def cielo(col=(.004,.007,.016),fuerza=1.,estrellas=True):
    w=bpy.data.worlds.new("cielo");bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();bg=t.nodes.new("ShaderNodeBackground");o=t.nodes.new("ShaderNodeOutputWorld");t.links.new(bg.outputs[0],o.inputs[0]);bg.inputs[0].default_value=(*col,1);bg.inputs[1].default_value=fuerza
    if estrellas:
        tc=t.nodes.new("ShaderNodeTexCoord");v=t.nodes.new("ShaderNodeTexVoronoi");v.inputs["Scale"].default_value=130;t.links.new(tc.outputs["Generated"],v.inputs["Vector"]);r=t.nodes.new("ShaderNodeMapRange");r.inputs[1].default_value=.0;r.inputs[2].default_value=.07;r.inputs[3].default_value=1;r.inputs[4].default_value=0;t.links.new(v.outputs["Distance"],r.inputs[0]);s=t.nodes.new("ShaderNodeSeparateColor");t.links.new(v.outputs["Color"],s.inputs[0]);p=t.nodes.new("ShaderNodeMath");p.operation="POWER";p.inputs[1].default_value=7;t.links.new(s.outputs[0],p.inputs[0]);m=t.nodes.new("ShaderNodeMath");m.operation="MULTIPLY";t.links.new(r.outputs[0],m.inputs[0]);t.links.new(p.outputs[0],m.inputs[1]);e=t.nodes.new("ShaderNodeEmission");e.inputs[0].default_value=(.85,.92,1,1);m2=t.nodes.new("ShaderNodeMath");m2.operation="MULTIPLY";m2.inputs[1].default_value=2.2;t.links.new(m.outputs[0],m2.inputs[0]);t.links.new(m2.outputs[0],e.inputs[1]);a=t.nodes.new("ShaderNodeAddShader");lp=t.nodes.new("ShaderNodeLightPath");mx=t.nodes.new("ShaderNodeMixShader");t.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]);t.links.new(bg.outputs[0],mx.inputs[1]);t.links.new(bg.outputs[0],a.inputs[0]);t.links.new(e.outputs[0],a.inputs[1]);t.links.new(a.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0])
    return bg
def motor(w=1920,h=1080,spp=48,blur=True,expo=0.,look="AgX - Medium High Contrast"):
    s=bpy.context.scene;s.render.engine="CYCLES";c=s.cycles;c.device="CPU";c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.max_bounces=6;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=2;c.transparent_max_bounces=36;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4;c.use_light_tree=True;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.fps=24;s.render.use_motion_blur=blur;s.render.motion_blur_shutter=.5;s.render.use_persistent_data=True;s.view_settings.view_transform="AgX"
    try:s.view_settings.look=look
    except Exception as e:print("look",e)
    s.view_settings.exposure=expo;s.render.image_settings.file_format="PNG";s.render.image_settings.color_depth="8"

def cielo_real(alt,rot,fuerza=.35,polvo=2.):
    """cielo físico (amanecer) que se puede apagar: devuelve los dos nodos de fuerza (día, noche)"""
    cielo((.004,.007,.02),1.);t=bpy.context.scene.world.node_tree;o=[n for n in t.nodes if n.type=="OUTPUT_WORLD"][0];ant=o.inputs[0].links[0].from_socket;s=t.nodes.new("ShaderNodeTexSky");s.sky_type="MULTIPLE_SCATTERING";s.sun_disc=False;s.sun_elevation=math.radians(alt);s.sun_rotation=math.radians(rot);s.aerosol_density=polvo;s.air_density=1.2;b=t.nodes.new("ShaderNodeBackground");b.inputs[1].default_value=fuerza;t.links.new(s.outputs[0],b.inputs[0]);a=t.nodes.new("ShaderNodeAddShader");t.links.new(b.outputs[0],a.inputs[0]);t.links.new(ant,a.inputs[1]);t.links.new(a.outputs[0],o.inputs[0]);return b.inputs[1]
def m_bruma(col,dens,alto):
    """velo de niebla: se deshace hacia arriba, con jirones"""
    m=bpy.data.materials.new("bruma");t=N(m);c=t.n("ShaderNodeTexCoord");s=t.n("ShaderNodeSeparateXYZ");t.l(c.outputs["Object"],s.inputs[0]);r=t.n("ShaderNodeMapRange",interpolation_type="SMOOTHERSTEP");r.inputs[1].default_value=0;r.inputs[2].default_value=alto;r.inputs[3].default_value=1;r.inputs[4].default_value=0;t.l(s.outputs[2],r.inputs[0]);z=t.ruido(.16,5);q=t.n("ShaderNodeMapRange");q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=.45;q.inputs[4].default_value=1.1;t.l(z.outputs[0],q.inputs[0]);k=t.mat("MULTIPLY",t.mat("MULTIPLY",r.outputs[0],q.outputs[0]),dens,True);e=t.n("ShaderNodeEmission");e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=1;m["luz"]=1;tp=t.n("ShaderNodeBsdfTransparent");x=t.n("ShaderNodeMixShader");t.l(k,x.inputs[0]);t.l(tp.outputs[0],x.inputs[1]);t.l(e.outputs[0],x.inputs[2]);o=t.n("ShaderNodeOutputMaterial");t.l(x.outputs[0],o.inputs[0]);return m,e.inputs[1]
def m_humo(col=(.62,.54,.46)):
    """bocanada de polvo blanda: opaca en el centro, nada en el borde; se apaga con el color del objeto"""
    m=bpy.data.materials.new("humo");t=N(m);l=t.n("ShaderNodeLayerWeight");l.inputs[0].default_value=.5;k=t.mat("POWER",t.mat("SUBTRACT",1.,l.outputs["Facing"]),2.2);z=t.ruido(1.6,5);q=t.n("ShaderNodeMapRange");q.inputs[1].default_value=.32;q.inputs[2].default_value=.68;t.l(z.outputs[0],q.inputs[0]);oi=t.n("ShaderNodeObjectInfo");a=t.mat("MULTIPLY",t.mat("MULTIPLY",k,q.outputs[0]),oi.outputs["Alpha"],True);d=t.n("ShaderNodeBsdfDiffuse");d.inputs[0].default_value=(*col,1);tp=t.n("ShaderNodeBsdfTransparent");x=t.n("ShaderNodeMixShader");t.l(a,x.inputs[0]);t.l(tp.outputs[0],x.inputs[1]);t.l(d.outputs[0],x.inputs[2]);o=t.n("ShaderNodeOutputMaterial");t.l(x.outputs[0],o.inputs[0]);return m

def m_haz(col=(1.,.88,.68)):
    """haz de luz de un foco: brillo aditivo que se apaga abajo y en los bordes"""
    m=bpy.data.materials.new("haz");t=N(m);l=t.n("ShaderNodeLayerWeight");l.inputs[0].default_value=.5;k=t.mat("POWER",t.mat("SUBTRACT",1.,l.outputs["Facing"]),1.6);c=t.n("ShaderNodeTexCoord");s=t.n("ShaderNodeSeparateXYZ");t.l(c.outputs["Generated"],s.inputs[0]);z=t.mat("ADD",t.mat("MULTIPLY",t.mat("POWER",s.outputs[2],1.4),.86),.14);oi=t.n("ShaderNodeObjectInfo");f=t.mat("MULTIPLY",t.mat("MULTIPLY",k,z),oi.outputs["Alpha"]);e=t.n("ShaderNodeEmission");e.inputs[0].default_value=(*col,1);t.l(f,e.inputs[1]);tp=t.n("ShaderNodeBsdfTransparent");a=t.n("ShaderNodeAddShader");t.l(e.outputs[0],a.inputs[0]);t.l(tp.outputs[0],a.inputs[1]);o=t.n("ShaderNodeOutputMaterial");t.l(a.outputs[0],o.inputs[0]);return m
