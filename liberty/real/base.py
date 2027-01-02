import bpy,math,random,os,sys,numpy as np
from mathutils import Vector as V,Matrix,Euler,Quaternion,noise
D=os.path.dirname(os.path.abspath(__file__)); TG=D+'/tex/g/'; FPS=30; PI=math.pi
sc=None; MC={}; FT={}; CH={}
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def lerp(a,b,k): return a+(b-a)*k
def outb(x,s=1.7): x=cl(x); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def hx(h): h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def init(w=540,s=16):
    global sc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=sc.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=w*16//9; r.fps=FPS
    c=sc.cycles; c.samples=s; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=16; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.blur_glossy=1
    r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.55; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; r.film_transparent=False
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.clip_end=200000; cam.data.clip_start=.05
    MC.clear(); CH.clear(); FT.clear(); return sc
# ---------- materiales ----------

def _nt(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); return m,nt,b
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,v in k.items():
        if a[0]=='_': n.inputs[a[1:].replace('_',' ')].default_value=v
        else: setattr(n,a,v)
    return n
def ramp(nt,src,stops):
    r=N(nt,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=hx(c) if isinstance(c,str) else (c,c,c,1)
    nt.links.new(src,r.inputs['Fac']); return r.outputs['Color']
def mat(col='#808080',r=.6,m=0,e=0,o=1,var=0,bump=0,sc_=6,sub=0,coat=0,spec=.5,tr=0,name=None):
    k=(col,r,m,e,o,var,bump,sc_,sub,coat,spec,tr)
    if k in MC: return MC[k]
    M,nt,b=_nt(name or 'm'+col); c=hx(col); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Specular IOR Level'].default_value=spec
    if e: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=e
    if o<1: b.inputs['Alpha'].default_value=o
    if coat: b.inputs['Coat Weight'].default_value=coat
    if tr: b.inputs['Transmission Weight'].default_value=tr
    if var or bump:
        tc=N(nt,'ShaderNodeTexCoord'); nz=N(nt,'ShaderNodeTexNoise',_Scale=sc_,_Detail=8,_Roughness=.65); nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        if var:
            hs=N(nt,'ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=c; mr=N(nt,'ShaderNodeMapRange',); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=1-var; mr.inputs['To Max'].default_value=1+var; nt.links.new(nz.outputs['Fac'],mr.inputs['Value']); nt.links.new(mr.outputs['Result'],hs.inputs['Value']); nt.links.new(hs.outputs['Color'],b.inputs['Base Color'])
        if bump:
            bu=N(nt,'ShaderNodeBump',_Strength=bump,_Distance=.02); nz2=N(nt,'ShaderNodeTexNoise',_Scale=sc_*6,_Detail=6); nt.links.new(tc.outputs['Object'],nz2.inputs['Vector']); nt.links.new(nz2.outputs['Fac'],bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
    MC[k]=M; return M
def mtex(f,s=1,r=.7,m=0,bumpf=None,bs=.3,tint=None,box=True,hue=None):
    k=(f,s,r,m,bumpf,tint,box,hue)
    if k in MC: return MC[k]
    M,nt,b=_nt(f); tc=N(nt,'ShaderNodeTexCoord'); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(s,s,s); nt.links.new(tc.outputs['Object' if box else 'UV'],mp.inputs['Vector'])
    def im(g,nc=False):
        t=N(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(TG+g,check_existing=True); 
        if nc: t.image.colorspace_settings.name='Non-Color'
        if box: t.projection='BOX'; t.projection_blend=.2
        nt.links.new(mp.outputs['Vector'],t.inputs['Vector']); return t.outputs['Color']
    c=im(f)
    if tint: mx=N(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; nt.links.new(c,mx.inputs[6]); mx.inputs[7].default_value=hx(tint); c=mx.outputs[2]
    nt.links.new(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if bumpf: bu=N(nt,'ShaderNodeBump',_Strength=bs,_Distance=.01); nt.links.new(im(bumpf,True),bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
    MC[k]=M; return M
# ---------- geometría ----------
def link(o,par=None):
    sc.collection.objects.link(o)
    if par: o.parent=par
    return o
def E(par=None,loc=(0,0,0),rot=(0,0,0),name='g'): o=bpy.data.objects.new(name,None); o.location=loc; o.rotation_euler=rot; return link(o,par)
def mesh(vs,fs,m,par=None,loc=(0,0,0),rot=(0,0,0),smooth=False,name='o',bevel=0,seg=2,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); me.update()
    if uv: 
        l=me.uv_layers.new(); 
        for p in me.polygons:
            for li in p.loop_indices: l.data[li].uv=uv[me.loops[li].vertex_index]
    me.materials.append(m) if not isinstance(m,(list,tuple)) else [me.materials.append(x) for x in m]
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot; link(o,par)
    if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.harden_normals=False; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); 
    if bevel:
        w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o
def box(m,x,y,z,loc=(0,0,0),rot=(0,0,0),par=None,bev=.01):
    a,b,c=x/2,y/2,z/2; vs=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    return mesh(vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,par,loc,rot,bevel=min(bev,min(x,y,z)*.45) if bev else 0)
def lathe(m,pr,loc=(0,0,0),rot=(0,0,0),par=None,seg=48,smooth=True,auto=True):
    vs=[];fs=[];n=len(pr)
    for i in range(seg):
        a=2*PI*i/seg
        for r,z in pr: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): fs.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
    o=mesh(vs,fs,m,par,loc,rot,smooth)
    o.data.validate(); 
    if smooth and auto:
        bpy.context.view_layer.objects.active=o
        es=o.modifiers.new('e','EDGE_SPLIT'); es.split_angle=math.radians(38)
    return o
def cyl(m,r,h,loc=(0,0,0),rot=(0,0,0),par=None,seg=32,r2=None,bev=0):
    r2=r if r2 is None else r2; b=min(bev,h*.4,r*.4)
    pr=[(0,-h/2),(r,-h/2),(r2,h/2),(0,h/2)] if not b else [(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r2,h/2-b),(r2-b,h/2),(0,h/2)]
    return lathe(m,pr,loc,rot,par,seg)
def sph(m,r,loc=(0,0,0),par=None,seg=32,s=(1,1,1)):
    n=seg//2; pr=[(r*math.sin(PI*k/n),-r*math.cos(PI*k/n)) for k in range(n+1)]; o=lathe(m,pr,loc,(0,0,0),par,seg,auto=False); o.scale=s; return o
def tubo(m,pts,r,par=None,res=6,cyc=False,loc=(0,0,0),radios=None,tipo='POLY'):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res//2; cu.use_fill_caps=True; sp=cu.splines.new(tipo); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    if radios: 
        for p,q in zip(sp.points,radios): p.radius=q
    sp.use_cyclic_u=cyc; sp.use_smooth=True; cu.materials.append(m); o=bpy.data.objects.new('t',cu); o.location=loc; return link(o,par)

def texto(s,m,size,loc=(0,0,0),rot=(PI/2,0,0),par=None,ext=.002,font='ArchivoBlack',al='CENTER'):
    cu=bpy.data.curves.new('x','FONT'); cu.body=s; cu.size=size; cu.extrude=ext; cu.align_x=al; cu.align_y='CENTER'
    if font not in FT: FT[font]=bpy.data.fonts.load(D+f'/fonts/{font}.ttf')
    cu.font=FT[font]; cu.materials.append(m); o=bpy.data.objects.new('x',cu); o.location=loc; o.rotation_euler=rot; return link(o,par)
def plano(m,x,y,loc=(0,0,0),rot=(0,0,0),par=None,uv=True): return mesh([(-x/2,-y/2,0),(x/2,-y/2,0),(x/2,y/2,0),(-x/2,y/2,0)],[(0,1,2,3)],m,par,loc,rot,uv=[(0,0),(1,0),(1,1),(0,1)])
def sol(dir_=(40,0,35),e=4,c='#fff3df',ang=.6): 
    l=bpy.data.lights.new('sol','SUN'); l.energy=e; l.color=hx(c)[:3]; l.angle=math.radians(ang); o=bpy.data.objects.new('sol',l); o.rotation_euler=[math.radians(x) for x in dir_]; return link(o)
def area(loc,tgt,e,s=1,c='#ffffff',sy=None,par=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=hx(c)[:3]; l.size=s
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); return link(o,par)
def punto(loc,e,r=.1,c='#ffffff',par=None): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=hx(c)[:3]; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); o.location=loc; return link(o,par)
# ---------- cielos ----------
SK={'dia':('#9cc4e6','#3f82cf','#245ba8',.48,.60,'#ffffff','#a8b8cc',1.05),'tormenta':('#59636c','#3c454f','#252c35',.30,.55,'#7d8791','#2c333c',.55),'tarde':('#f2c9a0','#6d93c4','#2c5596',.52,.66,'#fff0dd','#b79a9a',.95),'noche':('#1a2c5c','#0a1638','#050a1e',.55,.75,'#22335c','#0c1634',.6)}
def cielo(k='dia',esc=1.3,sem=0,fuerza=None):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); L=nt.links.new
    if k=='espacio':
        tc=N(nt,'ShaderNodeTexCoord'); vo=N(nt,'ShaderNodeTexVoronoi',_Scale=170); L(tc.outputs['Generated'],vo.inputs['Vector']); nz=N(nt,'ShaderNodeTexNoise',_Scale=3,_Detail=5); L(tc.outputs['Generated'],nz.inputs['Vector'])
        r=ramp(nt,vo.outputs['Distance'],[(0,1.),(.09,.9),(.14,0.)]); ma=N(nt,'ShaderNodeMath',operation='MULTIPLY'); sep=N(nt,'ShaderNodeSeparateColor'); L(vo.outputs['Color'],sep.inputs[0]); rr=ramp(nt,sep.outputs[0],[(.45,0.),(.97,1.)]); L(r,ma.inputs[0]); L(rr,ma.inputs[1]); L(ma.outputs[0],bg.inputs['Color']); bg.inputs['Strength'].default_value=fuerza or 2.6; return w
    h,z,t,a,b,c1,c2,f=SK[k]; tc=N(nt,'ShaderNodeTexCoord'); s=N(nt,'ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],s.inputs[0])
    gr=ramp(nt,s.outputs['Z'],[(0,h),(.07,h),(.3,z),(.8,t)]); ad=N(nt,'ShaderNodeMath',operation='ADD'); ad.inputs[1].default_value=.16; L(s.outputs['Z'],ad.inputs[0]); mx0=N(nt,'ShaderNodeMath',operation='MAXIMUM'); mx0.inputs[1].default_value=.05; L(ad.outputs[0],mx0.inputs[0])
    dx=N(nt,'ShaderNodeMath',operation='DIVIDE'); dy=N(nt,'ShaderNodeMath',operation='DIVIDE'); L(s.outputs['X'],dx.inputs[0]); L(mx0.outputs[0],dx.inputs[1]); L(s.outputs['Y'],dy.inputs[0]); L(mx0.outputs[0],dy.inputs[1]); cb=N(nt,'ShaderNodeCombineXYZ'); L(dx.outputs[0],cb.inputs[0]); L(dy.outputs[0],cb.inputs[1]); cb.inputs[2].default_value=sem
    n1=N(nt,'ShaderNodeTexNoise',_Scale=esc,_Detail=12,_Roughness=.58,_Distortion=.25); L(cb.outputs[0],n1.inputs['Vector']); msk=ramp(nt,n1.outputs['Fac'],[(a,0.),(b,1.)])
    mp=N(nt,'ShaderNodeMapping'); mp.inputs['Location'].default_value=(.05,.07,0); L(cb.outputs[0],mp.inputs['Vector']); n2=N(nt,'ShaderNodeTexNoise',_Scale=esc,_Detail=12,_Roughness=.58,_Distortion=.25); L(mp.outputs[0],n2.inputs['Vector']); sb=N(nt,'ShaderNodeMath',operation='SUBTRACT'); L(n1.outputs['Fac'],sb.inputs[0]); L(n2.outputs['Fac'],sb.inputs[1]); sh=N(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); sh.inputs[1].default_value=4; sh.inputs[2].default_value=.62; L(sb.outputs[0],sh.inputs[0]); cc=ramp(nt,sh.outputs[0],[(.15,c2),(.75,c1)])
    fd=ramp(nt,s.outputs['Z'],[(0,.25),(.12,1.)]); mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); L(msk,mu.inputs[0]); L(fd,mu.inputs[1]); mi=N(nt,'ShaderNodeMix',data_type='RGBA'); L(mu.outputs[0],mi.inputs[0]); L(gr,mi.inputs[6]); L(cc,mi.inputs[7]); L(mi.outputs[2],bg.inputs['Color']); bg.inputs['Strength'].default_value=fuerza or f; return w
# ---------- personas ----------
_A=None
def anim(n):
    global _A
    if _A is None: _A=np.load(D+'/lib/anims.npz')
    return _A[n+'|Q'],_A[n+'|L'],_A[n+'|O'],{b:i for i,b in enumerate(_A['names|'+n])}
def qn(a): return a/np.linalg.norm(a,axis=-1,keepdims=True)
class Persona:
    def __init__(s,nombre,loc=(0,0,0),rz=0,par=None,esc=1,caras=True):
        with bpy.data.libraries.load(D+f'/lib/{nombre}.blend',link=False) as (a,b): b.objects=[o for o in a.objects]
        ob=[o for o in b.objects if o]; s.arm=next(o for o in ob if o.type=='ARMATURE'); s.me=[o for o in ob if o.type=='MESH']
        for o in ob: sc.collection.objects.link(o)
        s.g=E(par,loc,(0,0,rz),nombre); s.g.scale=(esc,)*3; s.arm.parent=s.g; s.arm.rotation_mode='QUATERNION'; s.n=nombre
        bo=s.arm.data.bones; s.bn=[b.name for b in bo]; s.rel={}
        for b_ in bo: r=(b_.parent.matrix_local.inverted()@b_.matrix_local) if b_.parent else b_.matrix_local; s.rel[b_.name]=r.to_quaternion()
        for p in s.arm.pose.bones: p.rotation_mode='QUATERNION'
        s.h0=s.arm.location.z; s.fn=None; s.sk=s.me[0].data.shape_keys if s.me and s.me[0].data.shape_keys else None; s.rest={k:v.copy() for k,v in s.rel.items()}
        for o in s.me:
            for md in o.modifiers:
                if md.type=='ARMATURE': md.object=s.arm
    def bake(s,f0,f1,fn):
        """fn(t)-> dict(a=anim,f=frame, mix=(anim,frame,k), ov={bone:(ex,ey,ez)}, loc, rz, key={shape:val}, sz)"""
        K={}; fr=list(range(f0,f1+1)); B={b:np.zeros((len(fr),4)) for b in s.bn}; OL=np.zeros((len(fr),3)); OQ=np.zeros((len(fr),4)); GL=np.zeros((len(fr),3)); GR=np.zeros((len(fr),3)); SH={}
        for i,f in enumerate(fr):
            d=fn(f/FPS); q,o=s._ev(d['a'],d.get('f',0),d.get('stay',1))
            if d.get('mix'):
                a2,f2,k=d['mix']; q2,o2=s._ev(a2,f2,d.get('stay',1)); 
                for b in q: q[b]=q[b].slerp(q2.get(b,q[b]),k)
                o=(o[0].lerp(o2[0],k),o[1].slerp(o2[1],k))
            for b,e in d.get('ov',{}).items():
                b='Bip01 '+b
                if b in q: q[b]=q[b]@Euler(e).to_quaternion()
            for b,e in d.get('abs',{}).items(): q['Bip01 '+b]=s.rel['Bip01 '+b]@Euler(e).to_quaternion()
            if d.get('ik'): s._ik(q,o,d)
            for b in s.bn:
                v=(s.rel[b].inverted()@q[b]) if b in q else Quaternion(); 
                p=B[b][i-1] if i else None; v=np.array(v)
                if p is not None and np.dot(p,v)<0: v=-v
                B[b][i]=v
            z=s.h0/.9; OL[i]=(o[0].x*z,o[0].y*z,o[0].z*z); v=np.array(o[1]); 
            if i and np.dot(OQ[i-1],v)<0: v=-v
            OQ[i]=v; l=d.get('loc',s.g.location); GL[i]=tuple(l); r=d.get('rot',(0,0,d.get('rz',s.g.rotation_euler.z))); GR[i]=r
            for k,x in d.get('key',{}).items(): SH.setdefault(k,np.zeros(len(fr)))[i]=x
        def put(idb,path,arr):
            ad=idb.animation_data or idb.animation_data_create()
            if not ad.action: ad.action=bpy.data.actions.new('a')
            for c in range(arr.shape[1]):
                fc=ad.action.fcurve_ensure_for_datablock(idb,path,index=c if arr.shape[1]>1 else 0) if arr.shape[1]>1 else ad.action.fcurve_ensure_for_datablock(idb,path)
                fc.keyframe_points.clear(); fc.keyframe_points.add(len(fr)); co=np.empty(len(fr)*2); co[0::2]=fr; co[1::2]=arr[:,c]; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[1]*len(fr)); fc.update()
        for b in s.bn: put(s.arm,f'pose.bones["{b}"].rotation_quaternion',B[b])
        put(s.arm,'location',OL); put(s.arm,'rotation_quaternion',OQ); put(s.g,'location',GL); put(s.g,'rotation_euler',GR)
        if s.sk:
            for k,a in SH.items():
                if k in s.sk.key_blocks: s.sk.key_blocks[k].slider_max=2; put(s.sk,f'key_blocks["{k}"].value',a[:,None])
    def _ik(s,q,o,d):
        z=s.h0/.9; M=Matrix.LocRotScale(V(d.get('loc',s.g.location)),Euler(d.get('rot',(0,0,d.get('rz',s.g.rotation_euler.z)))),s.g.scale)@Matrix.LocRotScale(o[0]*z,o[1],V((.01,)*3)); Mi=M.inverted(); bo=s.arm.data.bones
        def mat_(b): 
            ch=[]; x=bo[b]
            while x: ch.append(x); x=x.parent
            m=Matrix()
            for x in reversed(ch):
                t=(x.parent.matrix_local.inverted()@x.matrix_local).to_translation() if x.parent else x.matrix_local.to_translation(); m=m@Matrix.LocRotScale(t,q[x.name],None)
            return m
        for sd,tg in d['ik'].items():
            tg,k=(tg if isinstance(tg,tuple) and len(tg)==2 and hasattr(tg[0],'__len__') else (tg,1)); U,F,H=[f'Bip01 {sd} {n}' for n in('UpperArm','Forearm','Hand')]; mu=mat_(U); mf=mat_(F); mh=mat_(H); A=mu.to_translation(); B=mf.to_translation(); C=mh.to_translation(); T_=(Mi@V(tg)); T_=C.lerp(T_,k); a=(B-A).length; c_=(C-B).length; dv=T_-A; D_=min(dv.length,(a+c_)*.998); dv=dv.normalized()
            po=d.get('pole',{}).get(sd,0) or tuple(Euler((0,0,d.get('rz',0))).to_matrix()@V((-.55 if sd=='R' else .55,.25,-1))); pv=(Mi.to_3x3()@V(po)) if po else (B-(A+C)/2); pv=pv-dv*pv.dot(dv); pv=pv.normalized() if pv.length>1e-5 else V((0,0,-1)); x=(a*a-c_*c_+D_*D_)/(2*D_); h=math.sqrt(max(0,a*a-x*x)); E_=A+dv*x+pv*h; W_=A+dv*D_
            R1=(B-A).rotation_difference(E_-A); wu=R1@mu.to_quaternion(); q[U]=mat_(bo[U].parent.name).to_quaternion().inverted()@wu; mf2=mat_(F); mh2=mat_(H); R2=(mh2.to_translation()-mf2.to_translation()).rotation_difference(W_-E_); hw=mh2.to_quaternion(); q[F]=mat_(U).to_quaternion().inverted()@(R2@mf2.to_quaternion())
            if d.get('mano',{}).get(sd): ho=Euler(d['mano'][sd]).to_quaternion(); q[H]=q[H]@ho
            cu=d.get('puno',{}).get(sd)
            if cu is not None:
                for n in range(1,5):
                    for j,kk in(('',1),('1',1.2),('2',.8)):
                        nm=f'Bip01 {sd} Finger{n}{j}'
                        if nm in q: q[nm]=s.rel[nm]@Euler((0,0,-cu*kk*1.0)).to_quaternion()
    def _ev(s,n,f,stay=1):
        Q,L,O,ix=anim(n); N_=len(Q); f=f%(N_-1) if f>=0 else 0; i=int(f); k=f-i; j=min(i+1,N_-1); q={}
        for b in s.bn:
            if b in ix: a=Quaternion(Q[i,ix[b]]); c=Quaternion(Q[j,ix[b]]); q[b]=a.slerp(c,k)
        m=Matrix(lerp(O[i],O[j],k).tolist()); l,r,_=m.decompose()
        if stay: l.x=0; l.y=0
        return q,(l,r)
def put(idb,path,fr,vals):
    """anima cualquier propiedad: vals lista de números o tuplas por fotograma"""
    a=np.array([v if hasattr(v,'__len__') else [v] for v in vals],float); ad=idb.animation_data or idb.animation_data_create()
    if not ad.action: ad.action=bpy.data.actions.new('a')
    for c in range(a.shape[1]):
        fc=ad.action.fcurve_ensure_for_datablock(idb,path,index=c) if a.shape[1]>1 else ad.action.fcurve_ensure_for_datablock(idb,path)
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(fr)); co=np.empty(len(fr)*2); co[0::2]=fr; co[1::2]=a[:,c]; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',[1]*len(fr)); fc.update()
def mover(o,f0,f1,loc=None,rot=None,esc=None):
    fr=list(range(f0,f1+1))
    if loc: put(o,'location',fr,[tuple(loc(f/FPS)) for f in fr])
    if rot: put(o,'rotation_euler',fr,[tuple(rot(f/FPS)) for f in fr])
    if esc: put(o,'scale',fr,[(lambda e:tuple(e) if hasattr(e,'__len__') else (e,)*3)(esc(f/FPS)) for f in fr])
def ver(o,f0,f1,fn):
    fr=list(range(f0,f1+1)); v=[0. if fn(f/FPS) else 1. for f in fr]; put(o,'hide_render',fr,v)
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        if fc.data_path=='hide_render': fc.keyframe_points.foreach_set('interpolation',[0]*len(fr))
# ---------- cámara ----------
def camara(f0,f1,ta,tb,KF,wi=None,wo=None,mano=.25,shake=None,lens=32):
    """KF: [(u0..1,pos,tgt,lens?)]; wi/wo: barrido de entrada/salida (yaw,pitch en grados)"""
    cam=sc.camera; fr=list(range(f0,f1+1)); P=[];R=[];F=[]; pq=None
    for f in fr:
        t=f/FPS; u=cl((t-ta)/(tb-ta)); i=0
        while i<len(KF)-2 and u>KF[i+1][0]: i+=1
        A=KF[i]; B=KF[min(i+1,len(KF)-1)]; k=ease((u-A[0])/max(1e-6,B[0]-A[0])) if len(KF)>2 or True else 0
        if len(KF)==2: k=cl((u-A[0])/max(1e-6,B[0]-A[0])); k=lerp(k,1-(1-k)**2.2,.75)
        p=V(A[1]).lerp(V(B[1]),k); g=V(A[2]).lerp(V(B[2]),k); ln=lerp(A[3] if len(A)>3 else lens,B[3] if len(B)>3 else lens,k)
        d=(p-g).length; n=lambda s_:noise.noise(V((t*.9,s_,1.7)))
        g=g+V((n(1),n(2),n(3)))*d*.012*mano
        if shake:
            s_=shake(t); 
            if s_: p=p+V((noise.noise(V((t*13,5,0))),noise.noise(V((t*13,9,0))),noise.noise(V((t*13,2,0)))))*s_*d*.06; g=g+V((noise.noise(V((t*15,1,0))),0,noise.noise(V((t*15,7,0)))))*s_*d*.06
        q=(g-p).to_track_quat('-Z','Y'); W=.13
        if wi and t<ta+W: x=(1-(t-ta)/W)**2; q=Quaternion((0,0,1),math.radians(wi[0]*x))@q@Quaternion((1,0,0),math.radians(wi[1]*x))
        if wo and t>tb-W: x=((t-(tb-W))/W)**2; q=Quaternion((0,0,1),math.radians(wo[0]*x))@q@Quaternion((1,0,0),math.radians(wo[1]*x))
        if pq and pq.dot(q)<0: q.negate()
        pq=q; P.append(tuple(p)); R.append(tuple(q)); F.append(ln)
    cam.rotation_mode='QUATERNION'; put(cam,'location',fr,P); put(cam,'rotation_quaternion',fr,R); put(cam.data,'lens',fr,F)
def foco(d,fs=2.8): c=sc.camera.data; c.dof.use_dof=True; c.dof.focus_distance=d; c.dof.aperture_fstop=fs
# ---------- piezas comunes ----------
def ik(p,lado,obj,polo=None):
    pb=p.arm.pose.bones[f'Bip01 {lado} Forearm']; c=pb.constraints.new('IK'); c.target=obj; c.chain_count=2; c.use_stretch=False
    if polo: c.pole_target=polo; c.pole_angle=0
    return c
def mventanas(pared='#b9b2a6',vid='#22384c',ex=2.2,ey=3.2,luz=0,sem=0):
    k=('v',pared,vid,ex,ey,luz,sem)
    if k in MC: return MC[k]
    M,nt,b=_nt('ventanas'); L=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); g=N(nt,'ShaderNodeNewGeometry'); s=N(nt,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); ad=N(nt,'ShaderNodeMath',operation='ADD'); L(s.outputs[0],ad.inputs[0]); L(s.outputs[1],ad.inputs[1]); cb=N(nt,'ShaderNodeCombineXYZ'); L(ad.outputs[0],cb.inputs[0]); L(s.outputs[2],cb.inputs[1])
    br=N(nt,'ShaderNodeTexBrick',offset=0.,squash=1.); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=ex; br.inputs['Row Height'].default_value=ey; br.inputs['Mortar Size'].default_value=.45; br.inputs['Mortar Smooth'].default_value=.02; br.inputs['Color1'].default_value=(0,0,0,1); br.inputs['Color2'].default_value=(1,1,1,1); br.inputs['Mortar'].default_value=(0,0,0,1); L(cb.outputs[0],br.inputs['Vector'])
    mi=N(nt,'ShaderNodeMix',data_type='RGBA'); L(br.outputs['Fac'],mi.inputs[0]); mi.inputs[6].default_value=hx(vid); mi.inputs[7].default_value=hx(pared); L(mi.outputs[2],b.inputs['Base Color']); rr=N(nt,'ShaderNodeMapRange'); L(br.outputs['Fac'],rr.inputs['Value']); rr.inputs['To Min'].default_value=.12; rr.inputs['To Max'].default_value=.8; L(rr.outputs[0],b.inputs['Roughness'])
    if luz:
        r=ramp(nt,br.outputs['Color'],[(.0,'#000000'),(.5,'#000000'),(.52,'#ffb95e'),(1,'#ffe3b0')]); inv=N(nt,'ShaderNodeMath',operation='SUBTRACT'); inv.inputs[0].default_value=1; L(br.outputs['Fac'],inv.inputs[1]); mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=luz; L(inv.outputs[0],mu.inputs[0]); L(r,b.inputs['Emission Color']); L(mu.outputs[0],b.inputs['Emission Strength'])
    MC[k]=M; return M
def ciudad(y0=60,n=26,sd=1,luz=0,par=None,ancho=140,hm=70,claro=True):
    R=random.Random(sd); cs=['#c9c3b8','#a9b4bf','#8f6f5c','#d8d2c6','#7f8f9f','#b58d74'] if not luz else ['#1b2130','#232a3a','#171c29']
    for i in range(n):
        x=-ancho/2+ancho*(i+.5)/n+R.uniform(-3,3); h=R.uniform(.25,1)**1.4*hm+10; w=R.uniform(7,13); y=y0+R.uniform(0,45); box(mventanas(cs[i%len(cs)],ex=R.choice([1.8,2.4,3.]),ey=R.choice([3.,3.4]),luz=luz),w,w*.9,h,(x,y,h/2),par=par,bev=0)
        if R.random()<.5: box(mat(cs[i%len(cs)]),w*.5,w*.5,3,(x,y,h+1.5),par=par,bev=0)
def arbol(loc,h=5,par=None,sd=0,c='#3f6b2a'):
    R=random.Random(sd); g=E(par,loc); tubo(mat('#5a4230',.9,bump=.5),[(0,0,0),(.05*h/5,0,h*.25),(0,.06,h*.5)],.035*h,g,radios=[1.2,.9,.6])
    vs=[];fs=[]
    for i in range(1500):
        a=R.uniform(0,2*PI); u=R.uniform(-1,1); r=(R.random()**.4); p=V((math.cos(a)*math.sqrt(1-u*u)*h*.3*r,math.sin(a)*math.sqrt(1-u*u)*h*.3*r,h*.64+u*h*.3*r)); p+=V((noise.noise(p*1.2)*.3*h*.3,noise.noise(p*1.2+V((5,0,0)))*.3*h*.3,0)); q=Euler((R.uniform(0,6),R.uniform(0,6),R.uniform(0,6))).to_matrix(); s=h*.03*R.uniform(.7,1.3); k=len(vs)
        for d in((-1,-.6,0),(1,-.6,0),(1,.6,0),(-1,.6,0)): vs.append(p+q@(V(d)*s))
        fs.append((k,k+1,k+2,k+3))
    mesh(vs,fs,mat(c,.7,var=.35,sc_=1.5),g); sph(mat('#25421a',.9),h*.2,(0,0,h*.64),g,16); return g
def palma(loc,h=7,par=None,sd=0,viento=0):
    R=random.Random(sd); g=E(par,loc); pts=[(viento*h*.5*(i/8)**2,0,h*(i/8)*(1-.15*viento*(i/8))) for i in range(9)]; tubo(mat('#7a6248',.9,bump=.6,sc_=10),pts,.16,g,radios=[1.3]+[1]*7+[.7]); c=V(pts[-1]); m=mat('#4f7d32',.6,var=.3)
    for i in range(13):
        a=2*PI*i/13+R.uniform(-.2,.2); L_=R.uniform(2.2,2.9); d=V((math.cos(a),math.sin(a),0)); 
        if viento: d=(d*(1-viento)+V((1,0,0))*viento*1.1).normalized()+V((0,math.sin(a)*.25,0))
        vs=[];fs=[]; n=14
        for j in range(n):
            u=j/(n-1); p=c+d*L_*u+V((0,0,.7*u-(1.9-1.5*viento)*u*u+math.cos(a)*.3*viento*u)); sd_=d.cross(V((0,0,1))).normalized(); w=.55*math.sin(PI*min(1,u*1.05+.05))**.7
            k=len(vs); t=d*.18
            vs+=[p,p+sd_*w+t+V((0,0,-.25*w)),p+sd_*w+t*1.9+V((0,0,-.28*w)),p+d*.1,p-sd_*w+t+V((0,0,-.25*w)),p-sd_*w+t*1.9+V((0,0,-.28*w))]; fs+=[(k,k+1,k+2,k+3),(k+3,k+5,k+4,k)]
        mesh(vs,fs,m,g)
    return g
def mtierra():
    if 'T' in MC: return MC['T']
    M,nt,b=_nt('tierra'); L=nt.links.new; uv=N(nt,'ShaderNodeTexCoord'); t=N(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(TG+'earth-blue-marble.jpg',check_existing=True); L(uv.outputs['UV'],t.inputs['Vector']); hs=N(nt,'ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.12; hs.inputs['Value'].default_value=1.45; L(t.outputs[0],hs.inputs['Color'])
    w=N(nt,'ShaderNodeTexImage'); w.image=bpy.data.images.load(TG+'earth-water.png',check_existing=True); w.image.colorspace_settings.name='Non-Color'; L(uv.outputs['UV'],w.inputs['Vector']); mr=N(nt,'ShaderNodeMapRange'); L(w.outputs[0],mr.inputs['Value']); mr.inputs['To Min'].default_value=.85; mr.inputs['To Max'].default_value=.38; L(mr.outputs[0],b.inputs['Roughness'])
    nz=N(nt,'ShaderNodeTexNoise',_Scale=2.1,_Detail=14,_Roughness=.62,_Distortion=.9); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.13,.13,.2); L(uv.outputs['Object'],mp.inputs['Vector']); L(mp.outputs[0],nz.inputs['Vector']); r=ramp(nt,nz.outputs['Fac'],[(.5,0.),(.66,1.)]); mi=N(nt,'ShaderNodeMix',data_type='RGBA'); L(r,mi.inputs[0]); L(hs.outputs[0],mi.inputs[6]); mi.inputs[7].default_value=(.9,.92,.95,1); L(mi.outputs[2],b.inputs['Base Color'])
    bu=N(nt,'ShaderNodeBump',_Strength=.35,_Distance=.05); L(r,bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value=.35; MC['T']=M; return M
def matm(c='#4f9dff',fz=1.6,pw=3.2):
    k=('atm',c,fz,pw)
    if k in MC: return MC[k]
    m=bpy.data.materials.new('atm'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; o=N(nt,'ShaderNodeOutputMaterial'); ge=N(nt,'ShaderNodeNewGeometry'); dt=N(nt,'ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(ge.outputs['Normal'],dt.inputs[0]); L(ge.outputs['Incoming'],dt.inputs[1]); ab=N(nt,'ShaderNodeMath',operation='ABSOLUTE'); L(dt.outputs['Value'],ab.inputs[0]); r=ramp(nt,ab.outputs[0],[(0,0.),(.12,.35),(.28,1.),(.34,.42),(.8,.08),(1,.05)]); em=N(nt,'ShaderNodeEmission'); em.inputs[0].default_value=hx(c); em.inputs[1].default_value=fz; tr=N(nt,'ShaderNodeBsdfTransparent'); mx=N(nt,'ShaderNodeMixShader'); mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); mu.inputs[1].default_value=.55; L(r,mu.inputs[0]); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); MC[k]=m; return m
def tierra(R=10,loc=(0,0,0),rot=(0,0,0)):
    g=E(None,loc,rot); bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=80,radius=1); o=bpy.context.object; o.parent=g; o.scale=(R,)*3; o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.materials.append(mtierra()); a=sph(matm(),R*1.06,(0,0,0),g,96); a.visible_shadow=False; return g
def satelite(par=None,loc=(0,0,0),esc=1):
    g=E(par,loc); g.scale=(esc,)*3; oro=mat('#d9a33a',.28,.9,bump=.9,sc_=9); bl=mat('#e9ebee',.45,.1); gr=mat('#4a4f57',.5,.6)
    box(oro,1.5,1.5,1.9,(0,0,0),par=g,bev=.05); box(bl,1.56,1.56,.18,(0,0,.9),par=g,bev=.03); box(bl,1.56,1.56,.18,(0,0,-.9),par=g,bev=.03); box(bl,.7,.06,.9,(0,-.78,0),par=g,bev=.02)
    for s in(-1,1):
        cyl(gr,.05,1.0,(s*1.2,0,0),(0,PI/2,0),g)
        for k in range(3):
            x=s*(2.35+k*1.55); box(mat('#dfe3e8',.35,.8),1.47,.04,2.3,(x,.02,0),par=g,bev=.01); p=box(mpanel(),1.4,.05,2.2,(x,0,0),par=g,bev=0)
        box(gr,4.6,.05,.05,(s*3.8,.05,0),par=g,bev=0)
    lathe(mat('#f3f4f6',.35,.05),[(0,.0),(.3,.03),(.62,.14),(.85,.3),(.87,.3),(.63,.1),(.3,-.02),(0,-.04)],(0,-.3,1.25),(math.radians(35),0,0),g); cyl(gr,.02,.5,(0,-.45,1.6),(math.radians(35),0,0),g); cyl(gr,.05,.35,(0,0,1.05),par=g)
    for x,y in((.5,.5),(-.5,.5)): cyl(gr,.012,1.1,(x,y,1.4),par=g)
    lathe(gr,[(0,.25),(.12,.25),(.16,.1),(.28,-.15),(.26,-.15),(.13,.1),(0,.12)],(0,0,-1.15),par=g); return g
def mpanel():
    if 'P' in MC: return MC['P']
    M,nt,b=_nt('panel'); L=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); s=N(nt,'ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); cb=N(nt,'ShaderNodeCombineXYZ'); L(s.outputs[0],cb.inputs[0]); L(s.outputs[2],cb.inputs[1]); br=N(nt,'ShaderNodeTexBrick',offset=0.); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.233; br.inputs['Row Height'].default_value=.22; br.inputs['Mortar Size'].default_value=.008; br.inputs['Color1'].default_value=hx('#0d2560'); br.inputs['Color2'].default_value=hx('#173a86'); br.inputs['Mortar'].default_value=hx('#aab4c4'); L(cb.outputs[0],br.inputs['Vector']); L(br.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.18; b.inputs['Metallic'].default_value=.3; MC['P']=M; return M
def cable(par,z0,z1,r=.05,x=0,y=0,m=None): return cyl(m or mat('#3b3f45',.45,.8),r,z1-z0,(x,y,(z0+z1)/2),par=par,seg=14)
def cablever(p0,p1,r=.06,n=7,paso=.5,par=None,m=None,seg=60):
    """cable trenzado entre dos puntos"""
    a=V(p0);b=V(p1); d=(b-a); q=d.to_track_quat('Z','Y'); L_=d.length; m=m or mat('#8d939b',.35,.9); g=E(par,a,q.to_euler()); K=max(6,int(L_/paso*10)); 
    for i in range(n): tubo(m,[(math.cos(2*PI*(i/n+k/10*1.))*r*.62,math.sin(2*PI*(i/n+k/10))*r*.62,L_*k/K) for k in range(K+1)],r*.42,g,res=6)
    return g
LEJOS={}
def oceano(tam=120,esc=1.0,chop=1.0,res=14,rep=1,f0=1,f1=2,c='#0b3a52',vel=1.,sem=0,loc=(0,0,0),espuma=0,lejos='plano'):
    me=bpy.data.meshes.new('mar'); o=bpy.data.objects.new('mar',me); o.location=(loc[0]-(rep-1)*tam/2,loc[1]-(rep-1)*tam/2,loc[2]); link(o); md=o.modifiers.new('o','OCEAN'); md.geometry_mode='GENERATE'; md.spatial_size=tam; md.size=1; md.resolution=res; md.viewport_resolution=res; md.wave_scale=esc; md.choppiness=chop; md.repeat_x=rep; md.repeat_y=rep; md.random_seed=sem; md.wind_velocity=14 if esc>2 else 9; md.wave_alignment=.2
    if espuma: md.use_foam=True; md.foam_layer_name='esp'; md.foam_coverage=espuma
    put(o,'modifiers["o"].time',[f0,f1],[f0/FPS*vel+5,f1/FPS*vel+5])
    M,nt,b=_nt('agua'); L=nt.links.new; b.inputs['Base Color'].default_value=hx(c); b.inputs['Roughness'].default_value=.12; b.inputs['Specular IOR Level'].default_value=.6; tc=N(nt,'ShaderNodeTexCoord'); nz=N(nt,'ShaderNodeTexNoise',_Scale=1.1,_Detail=9,_Roughness=.6); L(tc.outputs['Object'],nz.inputs['Vector']); bu=N(nt,'ShaderNodeBump',_Strength=.35,_Distance=.25); L(nz.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    if espuma:
        at=N(nt,'ShaderNodeAttribute',attribute_name='esp'); n3=N(nt,'ShaderNodeTexNoise',_Scale=2.5,_Detail=10,_Roughness=.7); L(tc.outputs['Object'],n3.inputs['Vector']); mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); L(at.outputs['Fac'],mu.inputs[0]); L(ramp(nt,n3.outputs[0],[(.4,0.),(.6,1.)]),mu.inputs[1]); mi=N(nt,'ShaderNodeMix',data_type='RGBA'); L(mu.outputs[0],mi.inputs[0]); mi.inputs[6].default_value=hx(c); mi.inputs[7].default_value=(.85,.9,.93,1); L(mi.outputs[2],b.inputs['Base Color'])
    me.materials.append(M); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.data.materials[0]=M
    if lejos=='plano': LEJOS[o.name]=plano(M,9000,9000,(loc[0],loc[1],loc[2]-.9*esc))
    elif lejos: # anillo: agua solo por fuera del arco de la presa
        A=np.linspace(-1.35,1.35,80); z=loc[2]-.9*esc; LEJOS[o.name]=mesh([(r*math.sin(a),r*math.cos(a)-900,z) for a in A for r in(903,7000)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(79)],M)
    return o
def estela(par,L_=95,w0=17,w1=46,x0=-16,z=.4):
    k='estela'
    if k not in MC:
        M,nt,b=_nt('estela'); Lk=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,1,1); Lk(tc.outputs['Object'],mp.inputs['Vector']); nz=N(nt,'ShaderNodeTexNoise',_Scale=.35,_Detail=12,_Roughness=.68,_Distortion=.6); Lk(mp.outputs[0],nz.inputs['Vector']); uv=N(nt,'ShaderNodeSeparateXYZ'); Lk(tc.outputs['UV'],uv.inputs[0]); f=ramp(nt,uv.outputs[0],[(0,0.),(.5,.25),(1,.62)]); e=N(nt,'ShaderNodeMath',operation='PINGPONG'); e.inputs[1].default_value=.5; Lk(uv.outputs[1],e.inputs[0]); ed_=ramp(nt,e.outputs[0],[(0,0.),(.1,.42),(.25,.16),(.5,.3)]); ad=N(nt,'ShaderNodeMath',operation='ADD'); Lk(f,ad.inputs[0]); Lk(ed_,ad.inputs[1]); a2=N(nt,'ShaderNodeMath',operation='ADD'); Lk(ad.outputs[0],a2.inputs[0]); Lk(nz.outputs[0],a2.inputs[1]); al=ramp(nt,a2.outputs[0],[(.98,0.),(1,0.)]); nt.nodes.remove(al.node); mr=N(nt,'ShaderNodeMapRange'); Lk(a2.outputs[0],mr.inputs['Value']); mr.inputs['From Min'].default_value=.95; mr.inputs['From Max'].default_value=1.3; Lk(mr.outputs[0],b.inputs['Alpha']); b.inputs['Base Color'].default_value=(.85,.92,.95,1); b.inputs['Roughness'].default_value=.9; MC[k]=M
    n=24; vs=[];uv=[];fs=[]
    for i in range(n+1):
        u=i/n
        for j in range(13): v=j/12; vs.append((x0-L_*(1-u),(v-.5)*2*lerp(w1,w0,u),z)); uv.append((u,v))
    for i in range(n):
        for j in range(12): a=i*13+j; fs.append((a,a+13,a+14,a+1))
    return mesh(vs,fs,MC[k],par,uv=uv)
def puff(par,loc,r,c='#d8d2c6',sd=0,d=1.1):
    """nube de humo/polvo volumétrica barata: esferas con borde suave"""
    k=('puff',c,d)
    if k not in MC:
        m=bpy.data.materials.new('puff'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; o=N(nt,'ShaderNodeOutputMaterial'); df=N(nt,'ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=hx(c); tr=N(nt,'ShaderNodeBsdfTransparent'); mx=N(nt,'ShaderNodeMixShader'); lw=N(nt,'ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; tc=N(nt,'ShaderNodeTexCoord'); nz=N(nt,'ShaderNodeTexNoise',_Scale=2.2,_Detail=6); L(tc.outputs['Object'],nz.inputs['Vector']); iv=N(nt,'ShaderNodeMath',operation='SUBTRACT'); iv.inputs[0].default_value=1; L(lw.outputs['Facing'],iv.inputs[1]); pw=N(nt,'ShaderNodeMath',operation='POWER'); pw.inputs[1].default_value=2.2; L(iv.outputs[0],pw.inputs[0]); mu=N(nt,'ShaderNodeMath',operation='MULTIPLY'); L(pw.outputs[0],mu.inputs[0]); L(ramp(nt,nz.outputs[0],[(.3,.15),(.65,1.)]),mu.inputs[1]); ob=N(nt,'ShaderNodeObjectInfo'); m2=N(nt,'ShaderNodeMath',operation='MULTIPLY'); L(mu.outputs[0],m2.inputs[0]); L(ob.outputs['Alpha'],m2.inputs[1]); L(m2.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(df.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); MC[k]=m
    o=sph(MC[k],r,loc,par,20); o.visible_shadow=False; return o
def nubepolvo(f0,f1,t0,loc,r=1.,n=8,c='#d8d2c6',sd=0,dur=1.2,sube=.5,par=None):
    R=random.Random(sd)
    for i in range(n):
        a=2*PI*i/n+R.uniform(-.3,.3); v=R.uniform(.6,1.2)*r; z=R.uniform(.1,.5)*r; o=puff(par,loc,1,c); s=R.uniform(.35,.6)*r
        def p(t): u=max(0,t-t0); k=1-math.exp(-3.2*u); return (loc[0]+math.cos(a)*v*k,loc[1]+math.sin(a)*v*k,loc[2]+z*k*.7+sube*u*.4*r)
        def e(t): u=t-t0; return .0001 if u<0 or u>dur else s*(.35+1.1*(1-math.exp(-3*u)))
        mover(o,f0,f1,p,None,e); fr=list(range(f0,f1+1)); put(o,'color',fr,[(1,1,1,cl(1-(f/FPS-t0)/dur)**1.3) for f in fr])
def chispas(f0,f1,t0,loc,n=30,v=3,m=None,s=.02,sd=0,g=9.8,dur=1.2,par=None,d=(0,0,1),ab=1.,piso=None):
    R=random.Random(sd); m=m or mat('#ffb040',.5,0,8)
    for i in range(n):
        q=(V(d)+V((R.gauss(0,ab),R.gauss(0,ab),R.gauss(0,ab)))).normalized()*v*R.uniform(.5,1.2); o=box(m,s*R.uniform(.7,2),s,s*R.uniform(.5,1),loc,par=par,bev=0); w=V((R.uniform(-9,9),R.uniform(-9,9),R.uniform(-9,9)))
        def p(t): u=max(0,t-t0); x=V(loc)+q*u+V((0,0,-.5*g*u*u)); 
        def p(t,q=q):
            u=max(0,t-t0); x=V(loc)+q*u+V((0,0,-.5*g*u*u))
            if piso is not None and x.z<piso: x.z=piso
            return tuple(x)
        mover(o,f0,f1,p,lambda t,w=w:tuple(w*max(0,t-t0)),lambda t:1 if 0<=t-t0<dur else .0001)
def ganso(loc,rz=0,par=None,esc=1.): return Persona('Bird_Goose_White_01',loc,rz,par,esc)
def posg(p,f0,f1,fn):
    """ganso: fn(t)->dict(loc,rz,cu=cuello adelante,cy=cuello giro,pico,al=alas,an=andar)"""
    fr=list(range(f0,f1+1)); D=[fn(f/FPS) for f in fr]
    def b(n,ax): 
        pb=p.arm.pose.bones['goose '+n]; pb.rotation_mode='XYZ'; return lambda vals: put(p.arm,f'pose.bones["goose {n}"].rotation_euler',fr,[tuple(v if k==ax else 0 for k in range(3)) if not hasattr(v,'__len__') else v for v in vals])
    put(p.g,'location',fr,[tuple(d.get('loc',p.g.location)) for d in D]); put(p.g,'rotation_euler',fr,[(d.get('rx',0),d.get('ry',0),d.get('rz',p.g.rotation_euler.z)) for d in D])
    for n,k in(('Neck',.5),('Neck1',.35),('Neck2',.25)): b(n,2)([(d.get('cy',0)*k,d.get('cl',0)*k,d.get('cu',0)*k) for d in D])
    b('Head',2)([(d.get('hy',0),0,d.get('hu',0)) for d in D]); b('Mouth',2)([d.get('pico',0) for d in D])
    for s,q in(('L',1),('R',-1)):
        b(f'{s} UpperArm',0)([(0,d.get('al',0)*q,d.get('al2',0)) for d in D]); b(f'{s} Thigh',2)([math.sin(d['an']+(0 if s=='L' else PI))*.5 if d.get('an') is not None else 0 for d in D])
