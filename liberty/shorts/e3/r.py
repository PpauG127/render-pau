# r.py <escena.ndjson> <carpeta> [--w 864] [--s 8]  : dibuja cada fotograma con Cycles
import bpy,sys,json,base64,time,os,math,tempfile
import numpy as np
from mathutils import Matrix
A=sys.argv[1:]; src,out=A[0],A[1]; opt=lambda k,d:type(d)(A[A.index(k)+1]) if k in A else d
W=opt('--w',864); SPP=opt('--s',8); H=W*16//9; os.makedirs(out,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=SPP; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='FAST' if SPP<24 else 'BALANCED'; c.denoising_prefilter='FAST'
c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=1; c.transmission_bounces=2; c.transparent_max_bounces=40; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=3; c.sample_clamp_direct=12; c.use_light_tree=False; c.seed=1
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.use_persistent_data=True; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=95
sc.view_settings.view_transform='Khronos PBR Neutral'; sc.view_settings.look='None'; sc.view_settings.exposure=0
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
root=bpy.data.objects.new('R',None); sc.collection.objects.link(root)
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cd.sensor_fit='VERTICAL'; cd.clip_start=.1; cd.clip_end=400
sd=bpy.data.lights.new('s','SUN'); sun=bpy.data.objects.new('s',sd); sc.collection.objects.link(sun); sd.angle=.035
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; nt.nodes.clear(); wd.cycles.sampling_method='NONE' if hasattr(wd.cycles,'sampling_method') else None
N=nt.nodes.new; o_=N('ShaderNodeOutputWorld'); mx=N('ShaderNodeMixShader'); lp=N('ShaderNodeLightPath'); b1=N('ShaderNodeBackground'); b2=N('ShaderNodeBackground'); tc=N('ShaderNodeTexCoord'); se=N('ShaderNodeSeparateXYZ'); mr=N('ShaderNodeMapRange'); rp=N('ShaderNodeValToRGB')
mr.inputs[1].default_value=-.06; mr.inputs[2].default_value=.55; L=nt.links.new; L(tc.outputs['Generated'],se.inputs[0]); L(se.outputs[2],mr.inputs[0]); L(mr.outputs[0],rp.inputs[0]); L(rp.outputs[0],b2.inputs[0]); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); g_=N('ShaderNodeMapRange'); g_.interpolation_type='SMOOTHSTEP'; g_.inputs[1].default_value=-.35; g_.inputs[2].default_value=.45; L(se.outputs[2],g_.inputs[0]); am=N('ShaderNodeMix'); am.data_type='RGBA'; L(g_.outputs[0],am.inputs[0]); L(am.outputs[2],b1.inputs[0]); L(b1.outputs[0],mx.inputs[1]); L(b2.outputs[0],mx.inputs[2]); L(mx.outputs[0],o_.inputs[0]); rp.color_ramp.elements.new(.35)
mats={}; imgs={}; meshes={}; objs={}; psrc={}; tmp=tempfile.mkdtemp()
def lin(t): return t
def proc(m,nt,bs,d):
    """texturas según el tipo de material"""
    k=d['k']; N=nt.nodes.new; L=nt.links.new; col=d['c']; P=d.get('p',{})
    if k in('madera','estuco','horm','tela','paja'): # coordenadas del propio objeto: la textura no resbala al moverse
        tc=N('ShaderNodeTexCoord'); oi=N('ShaderNodeObjectInfo'); ad_=N('ShaderNodeVectorMath'); ad_.operation='ADD'; ml_=N('ShaderNodeVectorMath'); ml_.operation='SCALE'; ml_.inputs[0].default_value=(17.3,9.1,5.7); L(oi.outputs['Random'],ml_.inputs['Scale']); L(tc.outputs['Object'],ad_.inputs[0]); L(ml_.outputs[0],ad_.inputs[1]); sw=N('ShaderNodeMapping'); sw.inputs['Rotation'].default_value=(math.pi/2,0,0); L(ad_.outputs[0],sw.inputs[0]); pos=sw.outputs[0]
    elif k=='ropa':
        uv=N('ShaderNodeUVMap'); pos=uv.outputs[0]
    else: geo=N('ShaderNodeNewGeometry'); pos=geo.outputs['Position']
    def mapp(sx,sy,sz,src=None):
        v=N('ShaderNodeMapping'); v.inputs['Scale'].default_value=(sx,sy,sz); L(src or pos,v.inputs[0]); return v.outputs[0]
    def noise(vec,sc_,det=3,ro=.55,dist=0):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=ro; n.inputs['Distortion'].default_value=dist; L(vec,n.inputs['Vector']); return n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0]
    def ramp(fac,stops):
        r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=stops[0][0],stops[-1][0]; e[0].color=(*stops[0][1],1); e[1].color=(*stops[-1][1],1)
        for p,q in stops[1:-1]: x=e.new(p); x.color=(*q,1)
        L(fac,r.inputs[0]); return r.outputs[0]
    def bump(h,s,dist=.02):
        b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=s; b.inputs['Distance'].default_value=dist; L(h,b.inputs['Height']); L(b.outputs[0],bs.inputs['Normal'])
    def mul(a,b,f=1):
        q=N('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=f; L(a,q.inputs[6]); L(b,q.inputs[7]); return q.outputs[2]
    def mixc(f,a,b):
        q=N('ShaderNodeMix'); q.data_type='RGBA'
        if hasattr(f,'node'): L(f,q.inputs[0])
        else: q.inputs[0].default_value=f
        for s,v in((6,a),(7,b)):
            if hasattr(v,'node'): L(v,q.inputs[s])
            else: q.inputs[s].default_value=(*v,1)
        return q.outputs[2]
    sh=lambda f:tuple(min(1,x*f) for x in col)
    if k=='tierra':
        v=mapp(.5,.5,1.0); w=noise(v,1.15,4,.55,.55); f=noise(pos,7,4,.62); big=noise(pos,.55,2,.5); st=noise(mapp(.35,.35,3.2),1.3,3,.5,.25)
        base=ramp(w,[(.28,sh(.5)),(.44,sh(.82)),(.488,sh(.95)),(.502,sh(1.32)),(.518,sh(.98)),(.60,sh(.78)),(.76,sh(1.1))]); g=ramp(f,[(.3,(.6,.6,.62)),(.7,(1.16,1.13,1.08))]); h=ramp(big,[(.32,(.66,.64,.64)),(.62,(1.08,1.06,1.03))]); e=ramp(st,[(.4,(.8,.79,.78)),(.6,(1.06,1.05,1.04))])
        L(mul(mul(mul(base,g),h),e),bs.inputs['Base Color'])
        ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.5; L(f,ad.inputs[0]); L(w,ad.inputs[2]); bump(ad.outputs[0],.6,.08)
    elif k=='tela': bump(noise(mapp(1,1,1),70,2),.12,.004)
    elif k=='ropa':
        a=noise(mapp(5,11,1),1,3,.55,1.6); f=noise(mapp(95,190,1),1,1,.5); sm=N('ShaderNodeMath'); sm.operation='MULTIPLY_ADD'; sm.inputs[1].default_value=.07; L(f,sm.inputs[0]); L(a,sm.inputs[2]); bump(sm.outputs[0],.55,.022); L(ramp(a,[(.3,sh(.86)),(.62,sh(1.06))]),bs.inputs['Base Color']); bs.inputs['Sheen Weight'].default_value=.08; bs.inputs['Sheen Roughness'].default_value=.5
    elif k=='piel': bs.inputs['Subsurface Weight'].default_value=.22; bs.inputs['Subsurface Radius'].default_value=(1,.32,.16); bs.inputs['Subsurface Scale'].default_value=.018; bs.inputs['Specular IOR Level'].default_value=.4; bs.inputs['Coat Weight'].default_value=.06; bs.inputs['Coat Roughness'].default_value=.35
    elif k=='pelo': bs.inputs['Specular IOR Level'].default_value=.45
    elif k=='cesped':
        se=N('ShaderNodeSeparateXYZ'); L(pos,se.inputs[0]); wv=N('ShaderNodeMath'); wv.operation='PINGPONG'; wv.inputs[1].default_value=P.get('b',1.1); L(se.outputs[P.get('ax',1)],wv.inputs[0]); gt=N('ShaderNodeMapRange'); gt.inputs[1].default_value=P.get('b',1.1)*.46; gt.inputs[2].default_value=P.get('b',1.1)*.54; L(wv.outputs[0],gt.inputs[0])
        a=mixc(gt.outputs[0],sh(1.12),sh(.8)); n=noise(pos,2.2,4,.6); n2=noise(mapp(1,1,1),38,3,.7); L(mul(mul(a,ramp(n,[(.3,(.86,.9,.8)),(.7,(1.08,1.04,1))])),ramp(n2,[(.3,(.62,.68,.55)),(.68,(1.22,1.18,1.1))])),bs.inputs['Base Color']); bump(n2,.7,.05)
    elif k=='horm':
        a=ramp(noise(pos,1.7,5,.65),[(.3,sh(.84)),(.7,sh(1.08))]); n2=noise(pos,55,2,.7); L(mul(a,ramp(n2,[(.35,(.82,.82,.82)),(.6,(1.05,1.05,1.05))])),bs.inputs['Base Color']); bump(n2,.25,.01)
    elif k=='madera':
        ax=P.get('ax',0); s=[13,13,13]; s[ax]=.9; v=mapp(*s); n=noise(v,1.0,4,.6,.7); L(ramp(n,[(.28,sh(.62)),(.45,sh(.95)),(.6,sh(1.08)),(.75,sh(.8))]),bs.inputs['Base Color']); bump(n,.25,.012)
    elif k=='paja':
        a=noise(mapp(5,85,85),1,3,.6,.5); f=noise(mapp(1.6,5,5),1,2,.6); bump(a,.9,.02); L(ramp(a,[(.3,sh(.58)),(.5,sh(.98)),(.72,sh(1.22))]),bs.inputs['Base Color'])
    elif k=='estuco': bump(noise(pos,26,4,.7),.35,.02)
    elif k=='humo':
        lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; L(lw.outputs['Facing'],iv.inputs[1]); pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.2; L(iv.outputs[0],pw.inputs[0]); ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=d['op']; L(pw.outputs[0],ml.inputs[0]); L(ml.outputs[0],bs.inputs['Alpha'])
    elif k=='hoja': bs.inputs['Specular IOR Level'].default_value=.25
    elif k=='agua':
        n=noise(mapp(1,1,1),P.get('s',2.6),3,.6,.6); bump(n,.35,.12)
def setmat(uid,d):
    m=mats.get(uid)
    key=json.dumps([d['k'],d.get('t'),'e' in d,d['op']<1,d.get('basic')])
    if m and m['key']==key and d['k'] in('','piel','pelo','hoja'):
        bs=m.node_tree.nodes['B']; 
        if not d.get('t') and not d.get('basic'): bs.inputs['Base Color'].default_value=(*d['c'],1)
        if not d.get('basic'):
            bs.inputs['Alpha'].default_value=d['op']
            if 'e' in d: bs.inputs['Emission Color'].default_value=(*d['e'],1); bs.inputs['Emission Strength'].default_value=d['ei']
        return
    if m is None: m=bpy.data.materials.new(uid[:8]); mats[uid]=m
    m['key']=key; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); L=nt.links.new
    tx=None
    if d.get('t'):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=imgs[d['t']]; u=nt.nodes.new('ShaderNodeUVMap'); mp=nt.nodes.new('ShaderNodeMapping'); r=d['rp']; mp.inputs['Scale'].default_value=(r[0],r[1],1); mp.inputs['Location'].default_value=(r[2],r[3],0); L(u.outputs[0],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); tx=t.outputs[0]
        if any(abs(x-1)>.01 for x in d['c']): q=nt.nodes.new('ShaderNodeMix'); q.data_type='RGBA'; q.blend_type='MULTIPLY'; q.inputs[0].default_value=1; L(tx,q.inputs[6]); q.inputs[7].default_value=(*d['c'],1); tx=q.outputs[2]
    if d.get('basic'):
        e=nt.nodes.new('ShaderNodeEmission'); e.name='B'; e.inputs[0].default_value=(*d['c'],1); 
        if tx: L(tx,e.inputs[0])
        L(e.outputs[0],o.inputs[0]); return
    b=nt.nodes.new('ShaderNodeBsdfPrincipled'); b.name='B'; b.inputs['Base Color'].default_value=(*d['c'],1); b.inputs['Roughness'].default_value=max(.08,d['r']); b.inputs['Metallic'].default_value=d['m']; b.inputs['Specular IOR Level'].default_value=.3; b.inputs['Alpha'].default_value=d['op']; L(b.outputs[0],o.inputs[0])
    if tx: L(tx,b.inputs['Base Color'])
    if d['k']=='map2': pass
    if tx and d['k']!='liso':
        bw=nt.nodes.new('ShaderNodeBump'); bw.inputs['Strength'].default_value=.25; bw.inputs['Distance'].default_value=.015; L(tx,bw.inputs['Height']); L(bw.outputs[0],b.inputs['Normal'])
    if 'e' in d: b.inputs['Emission Color'].default_value=(*d['e'],1); b.inputs['Emission Strength'].default_value=d['ei']
    if d['k']=='vcol':
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='C'; L(a.outputs[0],b.inputs['Base Color'])
    proc(m,nt,b,d)
f32=lambda s:np.frombuffer(base64.b64decode(s),np.float32); u32=lambda s:np.frombuffer(base64.b64decode(s),np.uint32)
def mkmesh(gid,g):
    P=f32(g['p']); I=u32(g['i']).astype(np.int32); me=bpy.data.meshes.new('m'); nt_=len(I)//3
    T=I.reshape(-1,3); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; I=T.ravel(); nt_=len(T)
    me.vertices.add(len(P)//3); me.vertices.foreach_set('co',P); me.loops.add(len(I)); me.loops.foreach_set('vertex_index',I); me.polygons.add(nt_); me.polygons.foreach_set('loop_start',np.arange(0,len(I),3,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(nt_,dtype=bool))
    if 'gr' in g and len(T)==len(u32(g['i']))//3:
        mi=np.zeros(nt_,np.int32)
        for a,n,k in g['gr']: mi[int(a):int(a+n)]=k
        me.polygons.foreach_set('material_index',mi)
    if 'u' in g: U=f32(g['u']).reshape(-1,2)[I]; uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',U.ravel())
    if 'c' in g:
        c_=f32(g['c']).reshape(-1,3); a=me.color_attributes.new('C','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.hstack([c_,np.ones((len(c_),1),np.float32)]).ravel())
    me.update(calc_edges=True)
    if 'n' in g: me.normals_split_custom_set_from_vertices(f32(g['n']).reshape(-1,3).tolist())
    meshes[gid]=me
lights=[]; dynid=set()
def step(o):
    for k,v in o['tex'].items():
        p=f'{tmp}/{k}.png'; open(p,'wb').write(base64.b64decode(v)); imgs[k]=bpy.data.images.load(p)
    for k,d in o['mats'].items(): setmat(k,d)
    for k,g in o['geos'].items(): mkmesh(k,g)
    dynid.update(int(k) for k in o['dyn'])
    for q in o['ob']:
        i,m=q[0],q[1]; ob=objs.get(i)
        if len(q)>2:
            me=meshes[q[2]]
            if ob is None: ob=bpy.data.objects.new(str(i),me); sc.collection.objects.link(ob); objs[i]=ob
            elif ob.data!=me: ob.data=me
            ms=q[3]
            if len(me.materials)!=len(ms):
                me.materials.clear()
                for x in ms: me.materials.append(mats[x])
            for j,x in enumerate(ms):
                if ob.material_slots[j].link!='OBJECT': ob.material_slots[j].link='OBJECT'
                ob.material_slots[j].material=mats[x]
            ob.visible_shadow=bool(q[4])
        M=Matrix([m[0:4],m[4:8],m[8:12],m[12:16]]).transposed(); 
        if str(i) not in o['dyn'] and i not in dynid: # separa caras coincidentes (evita cuadros negros en los cruces)
            for x,k_ in((0,7),(1,5),(2,3)): M[x][3]+=((i*k_)%13-6)*.00006
        ob.matrix_world=C@M
    for i,b in o['dyn'].items(): me=objs[int(i)].data; me.vertices.foreach_set('co',f32(b)); me.update()
    for i in o['hide']: objs[i].hide_render=True
    for i in o['show']: objs[i].hide_render=False
    m=o['cam']; cam.matrix_world=C@Matrix([m[0:4],m[4:8],m[8:12],m[12:16]]).transposed(); cd.angle=math.radians(o['fov']); cd.dof.use_dof='foc' in o; cd.dof.focus_distance=o.get('foc',5); cd.dof.aperture_fstop=o.get('fst',2.8); 
    x,y,z,s,h=o['sun']; from mathutils import Vector; sun.rotation_mode='QUATERNION'; sun.rotation_quaternion=Vector((x,-z,y)).to_track_quat('Z','Y'); sd.energy=s*1.4; sd.color=o['sunc']; 
    e=rp.color_ramp.elements; e[0].color=(*o['sky'][2],1); e[1].color=(*o['sky'][1],1); e[2].color=(*o['sky'][0],1); b2.inputs[1].default_value=1; A_=o.get('amb') or [.5+.5*q for q in o['sky'][1]]; am.inputs[7].default_value=(*A_,1); am.inputs[6].default_value=(A_[0]*.78,A_[1]*.66,A_[2]*.5,1); b1.inputs[1].default_value=h*.6
    for j in range(max(len(lights),len(o['lights']))):
        if j>=len(lights): ld=bpy.data.lights.new('p','POINT'); lo=bpy.data.objects.new('p',ld); sc.collection.objects.link(lo); lights.append(lo)
        lo=lights[j]; on=j<len(o['lights']); lo.hide_render=not on
        if on: x,y,z,i,r,g,b,rad=o['lights'][j]; lo.location=(x,-z,y); lo.data.energy=i*14; lo.data.color=(r,g,b); lo.data.shadow_soft_size=rad
T0=time.time()
for n,l in enumerate(open(src)):
    o=json.loads(l); step(o)
    if o.get('skip'): continue
    sc.render.filepath=f"{out}/{o['i']:05d}.jpg"; t=time.time(); bpy.ops.render.render(write_still=True); print('F',o['i'],round(time.time()-t,1),round(time.time()-T0),flush=True)
