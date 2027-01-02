# ¿Cómo vacías un mar entero? (Atlantropa) — escenas
import base,json
from base import *
from base import _nt
from asc import SO,sus,serio,HE,dia,salpica,cesped
T=json.load(open(D+'/mar.timing.json')); L=T['lines']; DUR=T['dur']
def c(i,j=0): return L[i]['cuts'][j]
def w(i,s,n=0): return [t for a,t in zip(L[i]['words'],L[i]['wt']) if a.strip('.,!?').lower()==s][n]
ESC=[]
def esc(a,b): return lambda f: ESC.append((a,b,f)) or f
t_=dict(a0=0,a1=c(0,1)-.07,b0=c(1)-.07,b1=c(1,1)-.07,c0=c(2)-.07,c1=c(2,1)-.07,d0=c(3)-.07,d1=c(3,1)-.07,d2=c(3,2)-.07,e0=c(4)-.07,e1=c(4,1)-.07,f0=c(5)-.07,f1=c(5,1)-.07,g0=c(6)-.07,g1=c(6,1)-.07,h0=c(7)-.07,h1=c(7,2)-.07,h2=c(7,3)-.07,i0=c(8)-.07,i1=c(8,1)-.07,i2=c(8,2)-.07,j0=c(9)-.07,j1=c(9,1)-.07,j2=c(9,2)-.07,fin=DUR)
for k_,v_ in t_.items(): globals()['T'+k_]=v_
# ---------- mapa en relieve ----------
LX=lambda lo:(lo+5.6)*.8; LY=lambda la:la-36.
def mmar(c='#0e5f86',o=1.,r=.16):
    k=('mmar',c,o)
    if k in MC: return MC[k]
    M,nt,b=_nt('mmar'); Lk=nt.links.new; b.inputs['Base Color'].default_value=hx(c); b.inputs['Roughness'].default_value=r; tc=N(nt,'ShaderNodeTexCoord'); nz=N(nt,'ShaderNodeTexNoise',_Scale=9,_Detail=8,_Roughness=.65); Lk(tc.outputs['Object'],nz.inputs['Vector']); bu=N(nt,'ShaderNodeBump',_Strength=.25,_Distance=.03); Lk(nz.outputs[0],bu.inputs['Height']); Lk(bu.outputs[0],b.inputs['Normal']); n2=N(nt,'ShaderNodeTexNoise',_Scale=.5,_Detail=5); Lk(tc.outputs['Object'],n2.inputs['Vector']); hs=N(nt,'ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=hx(c); mr=N(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.35; mr.inputs['From Max'].default_value=.65; mr.inputs['To Min'].default_value=.75; mr.inputs['To Max'].default_value=1.35; Lk(n2.outputs[0],mr.inputs['Value']); Lk(mr.outputs[0],hs.inputs['Value']); Lk(hs.outputs[0],b.inputs['Base Color']); MC[k]=M; return M
def niebla(M,b,nt,d0,d1,c='#a3c6ea'):
    Lk=nt.links.new; cd=N(nt,'ShaderNodeCameraData'); mr=N(nt,'ShaderNodeMapRange'); mr.inputs['From Min'].default_value=d0; mr.inputs['From Max'].default_value=d1; Lk(cd.outputs['View Distance'],mr.inputs['Value']); em=N(nt,'ShaderNodeEmission'); em.inputs[0].default_value=hx(c); em.inputs[1].default_value=1.; mx=N(nt,'ShaderNodeMixShader'); out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); Lk(mr.outputs[0],mx.inputs[0]); Lk(b.outputs[0],mx.inputs[1]); Lk(em.outputs[0],mx.inputs[2]); Lk(mx.outputs[0],out.inputs['Surface'])
def mapa(par=None,noche=None,ez=.75,nb=None):
    """noche: función t->x hasta donde se han encendido las luces"""
    d=np.load(D+'/lib/med.npz'); Z=d['Z']; q=d['q']; ny,nx=Z.shape; g=E(par); xs=LX(np.linspace(-13,37,nx)); ys=LY(np.linspace(48,28,ny)); X,Y=np.meshgrid(xs,ys)
    def grid(Z_,sel,m,name,st=1):
        Xs,Ys,Zs=X[::st,::st],Y[::st,::st],Z_[::st,::st]; a,b=Xs.shape; co=np.stack([Xs,Ys,Zs],-1).reshape(-1,3); i=np.arange(a*b).reshape(a,b); f=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],-1).reshape(-1,4)
        if sel is not None: f=f[sel[::st,::st][:-1,:-1].reshape(-1)]
        me=bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32)); me.update(); me.validate()
        uv=me.uv_layers.new(); u=np.stack([(co[:,0]-xs[0])/(xs[-1]-xs[0]),(co[:,1]-ys[-1])/(ys[0]-ys[-1])],-1); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); uv.data.foreach_set('uv',u[vi].ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(m); o=bpy.data.objects.new(name,me); return link(o,g)
    M,nt,b=_nt('mapa'); Lk=nt.links.new; t=N(nt,'ShaderNodeTexImage'); t.image=bpy.data.images.load(TG+'med_color.jpg',check_existing=True); tc=N(nt,'ShaderNodeTexCoord'); Lk(tc.outputs['UV'],t.inputs['Vector']); Lk(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.92; nz=N(nt,'ShaderNodeTexNoise',_Scale=7,_Detail=10,_Roughness=.65); Lk(tc.outputs['Object'],nz.inputs['Vector']); bu=N(nt,'ShaderNodeBump',_Strength=.5,_Distance=.05); Lk(nz.outputs[0],bu.inputs['Height']); Lk(bu.outputs[0],b.inputs['Normal'])
    if noche:
        n2=N(nt,'ShaderNodeTexImage'); n2.image=bpy.data.images.load(TG+'med_luces.jpg',check_existing=True); Lk(tc.outputs['UV'],n2.inputs['Vector']); r=ramp(nt,n2.outputs[0],[(.06,'#000000'),(.35,'#ff8a2a'),(.9,'#fff0cf')]); Lk(r,b.inputs['Emission Color']); se=N(nt,'ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'],se.inputs[0]); e_=E(None); va=N(nt,'ShaderNodeValue'); mr=N(nt,'ShaderNodeMapRange'); su=N(nt,'ShaderNodeMath',operation='SUBTRACT'); Lk(va.outputs[0],su.inputs[0]); Lk(se.outputs[0],su.inputs[1]); Lk(su.outputs[0],mr.inputs['Value']); mr.inputs['From Max'].default_value=1.2; mr.inputs['To Max'].default_value=7; Lk(mr.outputs[0],b.inputs['Emission Strength']); fr=list(range(noche[0],noche[1]+1)); put(nt,f'nodes["{va.name}"].outputs[0].default_value',fr,[noche[2](f/FPS) for f in fr])
    
    if nb: niebla(M,b,nt,*nb)
    nz2=N(nt,'ShaderNodeTexNoise',_Scale=26,_Detail=8,_Roughness=.7); Lk(tc.outputs['Object'],nz2.inputs['Vector']); mm=N(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mm.inputs[0].default_value=.55; Lk(t.outputs[0],mm.inputs[6]); Lk(ramp(nt,nz2.outputs[0],[(.3,.5),(.62,1.)]),mm.inputs[7]); Lk(mm.outputs[2],b.inputs['Base Color'])
    def mm_(c):
        if not nb: return mmar(c)
        M_=mmar(c).copy(); nt_=M_.node_tree; niebla(M_,next(n for n in nt_.nodes if n.type=='BSDF_PRINCIPLED'),nt_,*nb); return M_
    if nb:
        x0,x1,y0,y1=xs[0],xs[-1],ys[-1],ys[0]; K=500; mk=mm_('#0b4f78')
        for a,b_,c_,d_ in((-K,K,y1,K),(-K,K,-K,y0),(-K,x0,y0,y1),(x1,K,y0,y1)): mesh([(a,c_,0),(b_,c_,0),(b_,d_,0),(a,d_,0)],[(0,1,2,3)],mk,g)
    grid(Z*ez,None,M,'tierra'); z0=np.zeros_like(Z); at=grid(z0,q==1,mm_('#0b4f78'),'atl',2); me_=grid(z0,q==2,mm_('#1179a0'),'med',2); ne=grid(z0,q==3,mm_('#0b4f78'),'neg',2)
    return g,at,me_
def mhormigon(c='#b9b4a8',s=.12):
    k=('horm',c,s)
    if k in MC: return MC[k]
    M,nt,b=_nt('horm'); Lk=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); se=N(nt,'ShaderNodeSeparateXYZ'); Lk(tc.outputs['Object'],se.inputs[0]); cb=N(nt,'ShaderNodeCombineXYZ'); Lk(se.outputs[0],cb.inputs[0]); Lk(se.outputs[2],cb.inputs[1]); br=N(nt,'ShaderNodeTexBrick',offset=.5); br.inputs['Scale'].default_value=s; br.inputs['Brick Width'].default_value=2; br.inputs['Row Height'].default_value=.7; br.inputs['Mortar Size'].default_value=.012; br.inputs['Color1'].default_value=hx(c); br.inputs['Color2'].default_value=tuple(x*.82 for x in hx(c)[:3])+(1,); br.inputs['Mortar'].default_value=tuple(x*.45 for x in hx(c)[:3])+(1,); Lk(cb.outputs[0],br.inputs['Vector']); mp=N(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.12); Lk(tc.outputs['Object'],mp.inputs['Vector']); nz=N(nt,'ShaderNodeTexNoise',_Scale=s*2.2,_Detail=12,_Roughness=.68); Lk(mp.outputs[0],nz.inputs['Vector']); mx=N(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.75; Lk(br.outputs[0],mx.inputs[6]); Lk(ramp(nt,nz.outputs[0],[(.3,.45),(.65,1.)]),mx.inputs[7]); Lk(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; bu=N(nt,'ShaderNodeBump',_Strength=.35,_Distance=.3); Lk(nz.outputs[0],bu.inputs['Height']); Lk(bu.outputs[0],b.inputs['Normal']); MC[k]=M; return M
def presa(R=900,a0=-.75,a1=.75,alto=100,ncomp=5,torres=True,par=None):
    """muro curvo: coronación z=0 en y~0, aguas arriba +y; el centro del arco está aguas abajo (-y)"""
    g=E(par); ho=mhormigon(); P=[(9,-alto),(7,-1.5),(7,0),(-7,0),(-7,-2),(-8.5,-3),(-10,-14),(-22,-50),(-46,-alto)]; n=150; vs=[];fs=[]; k=len(P)
    for i in range(n+1):
        a=a0+(a1-a0)*i/n
        for y,z in P: r=R+y; vs.append((r*math.sin(a),r*math.cos(a)-R,z))
    for i in range(n):
        for j in range(k-1): a=i*k+j; fs.append((a,a+1,a+k+1,a+k))
    o=mesh(vs,fs,ho,g,smooth=False)
    for s in(-1,1):
        for z_,h in((.55,1.1),): mesh(*muro(R+s*6.6,a0,a1,0,1.1,.35,n),mat('#d8d3c6',.8),g)
    mesh([(r*math.sin(a),r*math.cos(a)-R,.03) for a in np.linspace(a0,a1,n+1) for r in(R-4,R+4)],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],mat('#4b4f54',.9),g)
    if torres:
        for i in range(-5,6):
            a=i*.13+.065; t=E(g,(R*math.sin(a),R*math.cos(a)-R,0),(0,0,-a)); box(ho,16,20,11,(0,-1,-4),par=t,bev=.3); box(mventanas('#cfc9bb','#2a4258',2.4,3.2),12,13,9,(0,-1,6),par=t,bev=0); box(mat('#8d4a38',.8),13.5,14.5,1,(0,-1,10.8),par=t,bev=.2)
    return g
def muro(r,a0,a1,z0,z1,e,n):
    vs=[];fs=[]
    for i in range(n+1): a=a0+(a1-a0)*i/n; vs+=[(x*math.sin(a),x*math.cos(a)-900,z) for x,z in((r-e/2,z0),(r-e/2,z1),(r+e/2,z1),(r+e/2,z0))]
    for i in range(n): fs+=[(4*i+j,4*i+j+1,4*i+j+5,4*i+j+4) for j in range(3)]
    return vs,fs
def barco(par=None,largo=90,c='#b23a2a',sd=1,cont=True):
    g=E(par); R=random.Random(sd); B=largo*.16; n=26; vs=[];fs=[]; Hh=largo*.10
    for i in range(n+1):
        u=i/n; x=(u-.5)*largo; f=min(1,((1-u)/.2)**.55) if u>.8 else min(1,.72+u*3); sh=1+.35*max(0,(u-.82)/.18)**1.5; 
        for (k_,z) in((0,-.5),(.72,-.45),(.95,0),(1,Hh/largo*10*.95*sh)): vs.append((x+(largo*.04*(z/Hh*1.0) if u>.85 and z>0 else 0),B/2*f*k_,z if z<=0 else Hh*sh)); 
        for (k_,z) in((1,1),(.95,0),(.72,-.45)): vs.append((x+(largo*.04 if u>.85 and z>0 else 0),-B/2*f*k_,z if z<=0 else Hh*sh))
    m=7
    for i in range(n):
        for j in range(m): a=i*m+j; b=i*m+(j+1)%m; fs.append((a,a+m,b+m,b))
    fs+= [tuple(range(m))[::-1],tuple(n*m+j for j in range(m))]; o=mesh(vs,fs,mat(c,.45,coat=.3,bump=.1,sc_=.3),g,smooth=False); es=o
    box(mat('#8a3a2c',.8),largo*.93,B*.86,.3,(-.01*largo,0,Hh),par=g,bev=0); wh=mat('#eef0f1',.5); pu=box(wh,largo*.07,B*.9,largo*.15,(-largo*.38,0,Hh+largo*.075),par=g,bev=.1); [box(mat('#1d2f3d',.1),.2,B*.8,largo*.012,(-largo*.344,0,Hh+largo*(.05+.025*k)),par=g,bev=0) for k in range(4)]; box(wh,largo*.03,B*1.05,largo*.02,(-largo*.36,0,Hh+largo*.14),par=g,bev=0); cyl(mat('#d98a1e',.5),largo*.018,largo*.07,(-largo*.43,0,Hh+largo*.16),par=g)
    if cont:
        cs=['#c8452e','#2f6fa8','#e0a526','#3f8f5a','#d9dcdd','#7a4a8a','#e0702a']; cl_=largo*.075; cw=B*.19; ch=largo*.026
        for i in range(8):
            h=R.choice([2,3,4,4,5]) if i<7 else 2
            for j in range(4):
                for k in range(max(1,h-R.choice([0,0,1]))): box(mat(cs[R.randrange(7)],.6),cl_*.96,cw*.95,ch*.96,(-largo*.29+i*cl_*1.03,(j-1.5)*cw,Hh+ch*(k+.55)),par=g,bev=0)
    return g
def cubo(par,c='#d8402e',agua=None):
    g=E(par); lathe(mat(c,.35,coat=.4),[(0,0),(.13,0),(.17,.32),(.185,.32),(.185,.345),(.165,.345),(.125,.015),(0,.015)],par=g); tubo(mat('#c9ccd0',.3,.8),[(.175*math.cos(a),0,.33+.19*math.sin(a)) for a in np.linspace(0,PI,14)],.007,g); cyl(mmar('#4fb4cf'),.16,.01,(0,0,.29),par=g) if agua else None; return g
def arena(x=120,y=60,loc=(0,0,0),c='#e3cf9f',orilla=False):
    n=90; R=random.Random(1); vs=[];fs=[]
    for i in range(n+1):
        for j in range(n+1): a=(i/n-.5)*x; b=(j/n-.5)*y; d=max(abs(a)/x,abs(b)/y); vs.append((a,b,(-(b+loc[1]-1.3)*.13 if orilla and b+loc[1]>1.3 else 0)+.05*noise.noise(V((a*.35,b*.35,0)))+.02*noise.noise(V((a*1.3,b*1.3,3)))))
    for i in range(n):
        for j in range(n): k=i*(n+1)+j; fs.append((k,k+n+1,k+n+2,k+1))
    return mesh(vs,fs,mat(c,.95,var=.12,bump=.6,sc_=3),None,loc,smooth=True)
def sombrilla(loc,c='#e2442f',rz=0):
    g=E(None,loc,(.12,.08,rz)); cyl(mat('#f2efe6',.5),.025,2.3,(0,0,1.1),par=g); n=16; wh=mat('#fbf7ee',.8); co=mat(c,.8)
    for i in range(n): a,b=2*PI*i/n,2*PI*(i+1)/n; mesh([(0,0,2.45),(.7*math.cos(a),.7*math.sin(a),2.3),(1.3*math.cos(a),1.3*math.sin(a),1.95),(1.3*math.cos(b),1.3*math.sin(b),1.95),(.7*math.cos(b),.7*math.sin(b),2.3)],[(0,1,4),(1,2,3,4)],wh if i%2 else co,g)
def espuma_orilla(y,x=60,z=.03,f0=1,f1=2):
    es=mat('#f4fafb',.8); 
    for i in range(70): o=sph(es,1,seg=8); px=(i/70-.5)*x; ph=(i*.618)%1; mover(o,f0,f1,lambda t,px=px,ph=ph:(px,y+.25*math.sin(t*1.6+px*.6)+.12*math.sin(px*3),z),None,lambda t,ph=ph:(.55,.09+.05*ph,.035))
def camello(loc,rz=0): return Persona('Camel_OneHump_01',loc,rz)
def posc(p,f0,f1,fn):
    fr=list(range(f0,f1+1)); D_=[fn(f/FPS) for f in fr]
    def b(n,ax,vals): pb=p.arm.pose.bones['dromedar '+n]; pb.rotation_mode='XYZ'; put(p.arm,f'pose.bones["dromedar {n}"].rotation_euler',fr,[tuple(v if k==ax else 0 for k in range(3)) for v in vals])
    put(p.g,'location',fr,[tuple(d.get('loc',p.g.location)) for d in D_]); put(p.g,'rotation_euler',fr,[(0,0,d.get('rz',p.g.rotation_euler.z)) for d in D_])
    for s,ph in(('L',0),('R',PI)):
        b(f'{s} UpperArm',2,[math.sin(d.get('an',0)+ph)*.35*d.get('k',1) for d in D_]); b(f'{s} Forearm',2,[-max(0,math.cos(d.get('an',0)+ph))*.45*d.get('k',1) for d in D_]); b(f'{s} Thigh',2,[math.sin(d.get('an',0)+ph+.6)*.32*d.get('k',1) for d in D_]); b(f'{s} Calf',2,[max(0,math.cos(d.get('an',0)+ph+.6))*.35*d.get('k',1) for d in D_])
    b('Neck',2,[d.get('cu',0) for d in D_]); b('Head',2,[d.get('hu',0) for d in D_])
# ================= A: el cubo =================
@esc(Ta0,Ta1)
def s_a0(f0,f1,ta,tb):
    cielo('dia',sem=9); sol((50,0,-25),4.6); arena(90,34,(0,-7,.0),orilla=True); oceano(60,.35,.9,13,4,f0,f1,c='#0f86a0',loc=(0,121.3,-.45),vel=1.2); espuma_orilla(4.55,50,-.37,f0,f1); sombrilla((-4.2,-2.5,0)); sombrilla((5,-4,0),'#2f7fc0',1); sombrilla((8.5,-2.2,0),'#e8b020',2)
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_look_around_01',f=10+t*28,loc=(-.35,.6,0),rz=PI-.12,ik={'R':(-.05,.62,.78)},puno={'R':1.2})); cb=cubo(None); mover(cb,f0,f1,lambda t:(-.05,.60,.22),lambda t:(0,.04*math.sin(t*3),0)); q=ganso((1.0,.5,0)); posg(q,f0,f1,lambda t:dict(rz=PI+.15+.5*ease((t-1.1)/.25),cu=-.3,cy=.4*math.sin(t*2)))
    for i,(x,y) in enumerate([(-16,70),(22,110)]): b=barco(None,30,['#b23a2a','#26527a'][i],i); b.location=(x,y,0); b.rotation_euler=(0,0,.5+i*2)
    camara(f0,f1,ta,tb,[(0,(2.2,-7.5,7.5),(0,10,1.0),26),(.55,(.9,-5.2,2.2),(0,3,1.35),26),(1,(.6,-4.4,1.75),(0,3,1.35),26)],wo=(70,0))
@esc(Ta1,Tb0)
def s_a1(f0,f1,ta,tb):
    cielo('dia',sem=9); sol((50,0,30),4.6); arena(90,34,(0,-7,.0),orilla=True); oceano(60,.35,.9,13,4,f0,f1,c='#0f86a0',loc=(0,121.3,-.45),vel=1.2); espuma_orilla(4.55,50,-.37,f0,f1); sombrilla((3.4,-.2,0),'#2f7fc0'); ph=lambda t:(t-ta-.05)/.62; d=.62
    def pc(t):
        u=ph(t)%1; 
        return V((.1,-.15,.55)).lerp(V((-.75,-.45,1.2)),ease(u/.42)) if u<.55 else V((-.75,-.45,1.2)).lerp(V((.1,-.15,.55)),ease((u-.55)/.4))
    ti=lambda t:(lambda u: ease((u-.18)/.2)-ease((u-.6)/.3))(ph(t)%1)
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=10+t*28,loc=(.1,.35,0),rz=-.1-.45*ti(t),key={**SO,'AK_25_JawOpen':.2},ov={'Spine1':(0,0,-.18*(1-ti(t)))},ik={'L':tuple(pc(t)+V((.10,-.16,.02))),'R':tuple(pc(t)+V((-.10,.14,.02)))},puno={'R':1.1,'L':1.1}))
    cb=cubo(None,agua=1); mover(cb,f0,f1,lambda t:pc(t)+V((.24*math.sin(1.5*ti(t)),0,-.24*math.cos(1.5*ti(t)))),lambda t:(0,-1.5*ti(t),0)); m=mat('#bfe6f0',.05,coat=1); R=random.Random(2)
    for k in range(3):
        t0=ta+.05+d*(k+.22)
        for i in range(34):
            v=V((-3.1+R.gauss(0,.5),-.9+R.gauss(0,.35),1.1+R.gauss(0,.55))); s=R.uniform(.02,.06); o=sph(m,s,seg=8); dt=R.uniform(0,.09); mover(o,f0,f1,lambda t,v=v,t0=t0,dt=dt:(lambda u:tuple(V((-.85,-.5,1.3))+v*u+V((0,0,-4.9*u*u))))(max(0,t-t0-dt)),None,lambda t,t0=t0,dt=dt:(1.5,1,1) if 0<t-t0-dt<.62 else .0001)
    q=ganso((-1.55,-.7,0)); posg(q,f0,f1,lambda t:(lambda u:dict(loc=(-1.25,-.55,.05*abs(math.sin(u*30))*(.6<u%1<.95)),rz=.75,cu=.1+.35*(.5<u%1<.8),cy=.7*math.sin(t*38)*(.55<u%1<.98),pico=.6*(.5<u%1<.98)))(ph(t)))
    camara(f0,f1,ta,tb,[(0,(.6,-4.5,1.4),(-.25,0,1.02),28),(1,(-.1,-3.9,1.35),(-.32,0,1.02),28)],wi=(-60,0),wo=(0,60))
# ================= B: el Atlántico lo rellena =================
def luzmapa(): cielo('dia',sem=3,fuerza=.9); sol((52,0,40),4.2)
def flechas(f0,f1,n=7,y=0,v=3.2,x0=-7,x1=6,par=None,c='#dff6ff'):
    m=mat(c,.5,0,1.1)
    for i in range(n*3):
        o=mesh([(-.3,.5,0),(.15,0,0),(-.3,-.5,0),(.0,-.5,0),(.45,0,0),(0,.5,0)],[(0,1,4,5),(1,2,3,4)],m,par,smooth=False); ln=(i%3)-1; ph=(i//3)/n+ln*.05
        def p(t,ph=ph,ln=ln): u=(t*v/(x1-x0)+ph)%1; x=lerp(x0,x1,u); k=min(1,abs(x+.0)/5); return (x,LY(35.95)+ln*(.12+1.5*k**1.3)*(1 if x<0 else .8)+(.35*min(1,max(0,x)/4)),.10)
        mover(o,f0,f1,p,None,lambda t,ph=ph:(lambda u:max(.001,math.sin(PI*u)**.6*(.30+.75*min(1,abs(lerp(x0,x1,u))/5))))((t*v/(x1-x0)+ph)%1))
@esc(Tb0,Tb1)
def s_b0(f0,f1,ta,tb):
    luzmapa(); mapa(nb=(20,48)); flechas(f0,f1)
    camara(f0,f1,ta,tb,[(0,(-15,-4,15),(6,1,0),30),(1,(-9.5,-2.0,8.5),(3.5,.8,0),30)],wi=(0,-60),wo=(0,0),mano=.1)
@esc(Tb1,Tc0)
def s_b1(f0,f1,ta,tb):
    luzmapa(); mapa(nb=(20,48)); flechas(f0,f1)
    camara(f0,f1,ta,tb,[(0,(-9.5,-2.0,8.5),(3.5,.8,0),30),(.55,(-2.2,-1.0,3.4),(.2,.05,0),30),(1,(-1.7,-.9,3.0),(.2,.05,0),30)],wo=(60,0),mano=.1)
# ================= C: la presa =================
@esc(Tc0,Tc1)
def s_c0(f0,f1,ta,tb):
    luzmapa(); mapa(nb=(20,48)); ho=mhormigon('#d6d1c4',3.); n=7; flechas(f0,f1)
    for i in range(n):
        y=LY(35.95)+(i-(n-1)/2)*.19; t0=ta+.18+i*.075; o=E(None); box(ho,.34,.185,.8,(0,0,-.05),par=o,bev=.015); box(mat('#8d4a38',.8),.2,.1,.1,(0,0,.4),par=o,bev=.01); mover(o,f0,f1,lambda t,y=y,t0=t0:(.05-.05*abs(y+.05),y,(7*max(0,t0-t)/.16*.55 if t<t0 else .05*math.sin((t-t0)*30)*math.exp(-9*(t-t0)))+.12),None,lambda t,t0=t0:1 if t>t0-.3 else .0001)
        nubepolvo(f0,f1,t0,(.05,y,.05),.45,6,c='#eef5f8',sd=i,dur=.6,sube=.1)
    camara(f0,f1,ta,tb,[(0,(-2.6,-2.6,2.3),(.1,0,.1),30),(1,(-1.5,-2.5,1.75),(.1,0,.12),30)],wi=(-60,0),wo=(0,-55),mano=.1,shake=lambda t:.9*max(0,1-abs(t-ta-.45)/.4))
@esc(Tc1,Td0)
def s_c1(f0,f1,ta,tb):
    dia(12,d=(50,0,35)); presa(); oceano(300,1.6,1.0,13,5,f0,f1,c='#0c4868',loc=(0,760,-9),vel=2,lejos='anillo'); o=plano(mmar('#0c4868'),9000,9000,(0,0,-62)); plano(mmar('#127a98'),3000,1600,(0,-800,-46))
    oceano(260,1.0,1.0,12,4,f0,f1,c='#127a98',loc=(0,-560,-45),vel=1.5); b=barco(None,70,'#26527a',4); b.location=(60,-170,-44); b.rotation_euler=(0,0,2.6)
    for i in(-3,-1,2): g=E(None,(900*math.sin(i*.12),900*math.cos(i*.12)-900,0)); am=mat('#e8a01c',.5); box(am,2.2,2.2,38,(0,0,19),par=g); box(am,46,1.6,1.8,(10,0,38),par=g); box(mat('#555b61',.7),6,3,4,(-11,0,37),par=g); cable(g,12,37,.12,24,0)
    camara(f0,f1,ta,tb,[(0,(-330,-270,95),(40,10,-12),25),(1,(-210,-230,48),(40,10,-10),25)],wi=(0,60),wo=(70,0),mano=.1)
# ================= D: barcos =================
@esc(Td0,Td1)
def s_d0(f0,f1,ta,tb):
    dia(12,d=(50,0,-35)); presa(a0=-.3,a1=.3,torres=False); oceano(160,1.0,1.0,13,4,f0,f1,c='#0c4868',loc=(0,330,-7),vel=1.5,lejos='anillo'); ti=ta+.55
    X=[(3.2,0,70,'#b23a2a',-PI/2+.06),(-26,34,60,'#26527a',-PI/2-.12),(38,52,64,'#2f7a52',-PI/2+.2),(-4,118,70,'#c98a1e',-PI/2+.1),(-48,120,70,'#7a3a5a',-PI/2)]
    for i,(x,y,l,co,rz) in enumerate(X): b=barco(None,l,co,i+2); mover(b,f0,f1,lambda t,x=x,y=y,i=i,l=l:(x,7.5+l*.53+y+(26*(max(0,ti-t))**1.0+1.6*math.sin(max(0,t-ti)*9)*math.exp(-4*max(0,t-ti)) if i==0 else 6*max(0,tb-t)),-6.5+.3*math.sin(t*2+i)),lambda t,rz=rz,i=i:(.02*math.sin(t*2+i),(.03*math.sin(max(0,t-ti)*10)*math.exp(-3*max(0,t-ti)) if i==0 else 0),rz))
    nubepolvo(f0,f1,ti,(5,8,1),2.2,8,c='#cfcabf',sd=2,dur=.8)
    h=Persona(HE); h.bake(f0,f1,lambda t:(lambda k:dict(a='m_idle_neutral_01',f=10+t*30,loc=(-.9,-2.6-.6*k,0.05),rz=PI+.1-.5*k,ik={'R':(-1.35-.3*k,-2.3,1.75+.1*math.sin(t*22)),'L':(-.45+.3*k,-2.3,1.75+.1*math.sin(t*22+1))},pole={'R':(1,0,-1),'L':(-1,0,-1)},key=sus()))(ease((t-ti)/.15))); q=ganso((.8,-2.5,.05)); posg(q,f0,f1,lambda t:dict(loc=(.8,-2.5,.05+.3*max(0,math.sin((t-ti)*10))*(0<t-ti<.32)),rz=PI-.1,cu=-.2,pico=.5*(t>ti)))
    camara(f0,f1,ta,tb,[(0,(1.2,-10.5,4.4),(.7,2,2.1),26),(1,(.8,-9.4,3.8),(.7,2,2.2),26)],wi=(-70,0),wo=(0,55),shake=lambda t:1.3*math.exp(-6*(t-ti)) if t>ti else 0)
def banera(par=None,l=80,esp=True):
    g=E(par); en=mat('#fbfaf6',.12,coat=1); oro=mat('#d9a33a',.2,.95); B=l*.5; H=l*.36
    o=lathe(en,[(0,0),(.55,.0),(.72,.08),(.86,.35),(.95,.85),(1.0,1.0),(1.06,1.03),(1.07,.97),(1.02,.93)][::-1]+[],par=g,seg=96); o.scale=(l/2,B/2,H); o2=lathe(en,[(0,.06),(.52,.06),(.68,.13),(.81,.38),(.91,.88),(.97,1.0),(1.0,1.02)],par=g,seg=96); o2.scale=(l/2,B/2,H)
    for x in(-1,1):
        for y in(-1,1): tubo(oro,[(x*l*.27,y*B*.27,H*.12),(x*l*.31,y*B*.33,-H*.02),(x*l*.29,y*B*.31,-H*.16),(x*l*.31,y*B*.34,-H*.2)],l*.018,g,radios=[1.6,1.2,.8,1.5]); sph(oro,l*.028,(x*l*.31,y*B*.34,-H*.2),g,16)
    wa=cyl(mmar('#35a5c4'),1,.01,(0,0,H*.80),par=g,seg=72); wa.scale=(l/2*.89,B/2*.89,1)
    tubo(oro,[(-l*.50,0,H*.9),(-l*.50,0,H*1.45),(-l*.47,0,H*1.55),(-l*.42,0,H*1.55),(-l*.39,0,H*1.42)],l*.016,g); [cyl(oro,l*.02,l*.03,(-l*.5,s*l*.06,H*1.1),par=g) for s in(-1,1)]; [tubo2_(oro,l*.035,l*.006,(-l*.5,s*l*.06,H*1.18),g) for s in(-1,1)]
    return g,H
def tubo2_(m,R,r,loc,par): return tubo(m,[(R*math.cos(a),R*math.sin(a),0) for a in np.linspace(0,2*PI,25)[:-1]],r,par,4,True,loc)
def patito(par,loc,s,rz=0): g=E(par,loc,(0,0,rz)); g.scale=(s,)*3; am=mat('#ffd21e',.25,coat=.6); sph(am,1,(0,0,.55),g,32,(1.15,.85,.72)); sph(am,.6,(.55,0,1.55),g,32); sph(am,.4,(-1.05,0,.85),g,20,(1,.7,.6)); sph(mat('#f07a1a',.3),.25,(1.15,0,1.45),g,20,(1.2,1.1,.45)); [sph(mat('#101010',.1),.085,(.98,y*.27,1.72),g,14) for y in(-1,1)]; return g
@esc(Td1,Td2)
def s_d1(f0,f1,ta,tb):
    dia(12,d=(52,0,30)); presa(a0=-.5,a1=.5); oceano(300,1.6,1.0,12,4,f0,f1,c='#0c4868',loc=(0,610,-9),vel=2,lejos='anillo'); oceano(260,1.0,1.0,12,4,f0,f1,c='#127a98',loc=(0,-560,-60),vel=1.5); g,H=banera(None,72); b=barco(g,56,'#b23a2a',2); b.location=(1,2,H*.82); patito(g,(17,-10.5,H*.8),4.2,-.9); p=lambda t:(0,lerp(52,4,ease((t-ta)/(tb-ta))),lerp(-16,20,ease((t-ta)/(tb-ta)/.85))); mover(g,f0,f1,p,lambda t:(.03*math.sin(t*4),.04*math.sin(t*3),.12)); cu=mat('#2c3138',.5,.5)
    for x in(-1,1):
        for y in(-1,1): tubo(cu,[(x*30,y*13,H*.95),(x*6,y*3,150)],.45,g)
    R=random.Random(3)
    for i in range(40): o=sph(mat('#bfe6f0',.05,coat=1),R.uniform(.3,.9),seg=8); x=R.uniform(-32,32); ph=R.random(); mover(o,f0,f1,lambda t,x=x,ph=ph:(lambda u,q:(q[0]+x,q[1]-16,q[2]+2-40*u*u))((t*1.5+ph)%1,p(t)))
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_cheer_03',f=20+(t-ta)*32,loc=(0,0,0),rz=0)); h.g.scale=(1,)*3
    camara(f0,f1,ta,tb,[(0,(-60,-150,62),(0,12,6),30),(1,(-30,-118,70),(0,6,22),30)],wi=(0,-60),wo=(60,0),mano=.1)
@esc(Td2,Te0)
def s_d2(f0,f1,ta,tb):
    dia(12,d=(52,0,-30)); pv=E(); mover(pv,f0,f1,lambda t:(0,0,60.3+.5*(t-ta)),lambda t:(.03*math.sin(t*3.4),.05*math.sin(t*2.6),.5)); g,H=banera(pv,12); b=barco(g,7.4,'#b23a2a',2); b.location=(.7,.75,H*.80); oceano(300,1.6,1.0,12,4,f0,f1,c='#0c4868',loc=(0,500,0),vel=2); es=mat('#fdfefe',.6)
    patito(g,(.75,-2.1,H*.80),.5,-1.2); R=random.Random(5)
    for i in range(150): a=R.uniform(0,2*PI); r=R.uniform(.62,.86); sph(es,R.uniform(.08,.3),(6*r*math.cos(a)*.98,3*r*math.sin(a)*.98,H*.82+R.uniform(0,.12)),g,10)
    bu=mat('#e8f6fb',.02,coat=1,o=.35)
    for i in range(16): o=sph(bu,R.uniform(.08,.22),seg=16); x,y,ph=R.uniform(-5,5),R.uniform(-3,2),R.random(); mover(o,f0,f1,lambda t,x=x,y=y,ph=ph:(x+.3*math.sin(t*3+ph*9),y,63.5+3.5*((t*.5+ph)%1)))
    for x in(-1,1):
        for y in(-1,1): tubo(mat('#2c3138',.5,.5),[(x*5,y*2.2,H*.95),(x*1,y*.5,26)],.06,g)
    h=Persona(HE,par=g); h.bake(f0,f1,lambda t:dict(a='m_wave_01',f=20+(t-ta)*34,loc=(-2.1,-1.45,H*.80-.55),rz=-.45,key=SO)); q=ganso((0,0,0),par=g,esc=1.3); posg(q,f0,f1,lambda t:dict(loc=(-.7,-1.55,H*.80-.02+.05*math.sin(t*5)),rz=-.3+.3*math.sin(t*3),cu=.1*math.sin(t*6),pico=.3))
    camara(f0,f1,ta,tb,[(0,(-1.8,-10.4,69.3),(-.5,-1.5,64.3),27),(1,(-.9,-8.6,68.2),(-.5,-1.5,64.5),27)],wi=(-60,0),wo=(0,60),mano=.15)
# ================= E: el sol =================
def muelle(par=None):
    wd=mtex('hardwood2_diffuse.jpg',.45,.8,tint='#b89a78',bumpf='hardwood2_bump.jpg'); ps=mat('#5a4634',.95,bump=.6,sc_=8); al=mat('#3f5a34',.95,bump=.9,sc_=12)
    for i in range(34): box(wd,2.4,.27,.07,(0,-5+i*.3,.0),par=par,bev=.01)
    for y in(-4.6,-1.9,.8,3.5,5.0):
        for x in(-1.05,1.05): cyl(ps,.13,7,(x,y,-3.2),par=par,bev=.02); cyl(al,.137,3.2,(x,y,-3.8),par=par); tubo(mat('#c8b080',.9),[(x+.15*math.cos(a),y+.15*math.sin(a),-.35+.02*k) for k in range(4) for a in np.linspace(0,2*PI,12)[:-1]],.02,par) if y>3 else None
    [box(ps,.14,10.2,.16,(x,0,-.11),par=par) for x in(-1.05,1.05)]
def barca(par,c='#2f7fc0',l=3.4):
    g=E(par); n=16; vs=[];fs=[]; m=7
    for i in range(n+1):
        u=i/n; x=(u-.5)*l; f=math.sin(PI*min(1,.18+u*.84))**.6 if u>.5 else .82+.18*min(1,u*2); f=f if u<1 else .03
        for a in np.linspace(-1,1,m): vs.append((x,f*l*.2*a,l*.16*(abs(a)**2.2)+(.06*l*max(0,u-.6)*2)))
    for i in range(n):
        for j in range(m-1): a=i*m+j; fs.append((a,a+m,a+m+1,a+1))
    o=mesh(vs,fs,mat(c,.5,coat=.3),g,smooth=True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05; [box(mat('#c9a06a',.7),.28,l*.36,.04,(x,0,l*.12),par=g) for x in(-.7,.3)]; return g
@esc(Te0,Te1)
def s_e0(f0,f1,ta,tb):
    cielo('tarde',sem=6); sol((66,0,178),5.5,'#ffe2b0',1.5); oceano(120,.5,.9,13,4,f0,f1,c='#1a7f9c',loc=(0,170,-.9),vel=1); muelle(); s=sph(mat('#fff3cf',.5,0,26),62,(10,900,175),seg=40); s.visible_shadow=False; sph(mat('#ffd98a',.5,0,2.2,o=.22),85,(10,902,175),seg=40).visible_shadow=False
    for i in range(26):
        o=puff(None,(0,0,0),1,'#ffffff'); R=random.Random(i); x,y,ph=R.uniform(-12,12),R.uniform(9,40),R.random(); mover(o,f0,f1,lambda t,x=x,y=y,ph=ph:(x+.5*math.sin(t*2+ph*9),y,-1+6.5*((t*.45+ph)%1)),None,lambda t,ph=ph:(lambda u:1.9*math.sin(PI*u)+.01)((t*.45+ph)%1)); fr=list(range(f0,f1+1)); put(o,'color',fr,[(1,1,1,.45)]*len(fr))
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=10+t*30,loc=(-.35,2.9,.04),rz=PI-.1,ik={'R':(.0,3.05,1.78)},pole={'R':(1,0,-.3)})); q=ganso((.5,3.2,.04)); posg(q,f0,f1,lambda t:dict(rz=PI+.2,cu=-.35))
    area((-3,-3,4),(0,3,1),160,2,'#ffe0b8'); b=barca(None); mover(b,f0,f1,lambda t:(2.3,4.2,-.95+.05*math.sin(t*3)),lambda t:(.05*math.sin(t*3),0,1.5))
    camara(f0,f1,ta,tb,[(0,(.9,-3.4,1.9),(.1,10,2.3),27),(1,(.45,-1.6,1.6),(.1,10,2.9),27)],wi=(0,-55),wo=(-60,0))
@esc(Te1,Tf0)
def s_e1(f0,f1,ta,tb):
    d=tb-ta; k=lambda t:ease((t-ta-.1)/(d-.45)); cielo('dia',sem=15); S=sol((50,0,-30),4.6); mover(S,f0,f1,None,lambda t:(math.radians(38+22*abs(math.sin(t*9))),0,math.radians(-60+((t-ta)*420)%130))); zl=lambda t:-.9-2.9*k(t)
    o=oceano(120,.3,.8,13,4,f0,f1,c='#1490ad',loc=(0,150,0),vel=3); z0=o.location.z; mover(o,f0,f1,lambda t:(o.location.x,o.location.y,zl(t))); pl_=base.LEJOS[o.name]; mover(pl_,f0,f1,lambda t:(0,150,zl(t)-.27)); ar=arena(120,60,(0,18,-3.55),'#e6d6ad'); muelle(); arena(60,16,(0,-12.6,-.3)); 
    for i,(x,y,co,rz) in enumerate([(2.6,1.4,'#2f7fc0',1.3),(-2.9,3.0,'#d8402e',1.8),(3.6,5.2,'#e8b020',.9)]): b=barca(None,co); zb=-3.5; mover(b,f0,f1,lambda t,x=x,y=y,i=i:(x,y,max(-3.48,zl(t)-.05+.04*math.sin(t*6+i))),lambda t,rz=rz,i=i:(lerp(.05*math.sin(t*6+i),.42*(1 if i%2 else -1),ease((-3.2-zl(t))/.35)),0,rz))
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a=['m_idle_neutral_01','m_idle_look_around_01','m_idle_waiting_01'][int((t-ta)/.28)%3],f=10+int((t-ta)/.28)*40+t*30,loc=(-.3,4.5,.04),rz=.5+.25*math.sin(int((t-ta)/.28)*2.1),key=sus(.4+.6*k(t)),ik={'R':(-.55,4.15,1.12)},puno={'R':1.2})); tubo(mat('#3a2a1c',.6),[(-.5,4.3,1.0),(-.9,3.3,1.9),(-1.5,2.0,2.45),(-1.9,1.3,2.5)],.018,None,radios=[1.4,1,.6,.3]); tubo(mat('#eef2f4',.4),[(-1.9,1.3,2.5),(-1.9,1.3,-3.4)],.006); q=ganso((.55,4.6,.04)); posg(q,f0,f1,lambda t:dict(rz=-.2+.5*math.sin(int((t-ta)/.28)*1.7),cu=.5*k(t),hu=.2))
    R=random.Random(6); [lathe(mat(['#e0702a','#d8c0a0','#c86a8a'][i%3],.8),[(0,.0),(.10,.02),(.12,.05),(.06,.09),(0,.11)],(R.uniform(-4,4),R.uniform(-2,5),-3.53),seg=10) for i in range(14)]
    camara(f0,f1,ta,tb,[(0,(5.6,-3.2,1.7),(-.1,3.9,-.9),26),(1,(4.9,-3.4,.9),(-.1,3.8,-1.2),26)],wi=(60,0),wo=(0,60),mano=.1)
# ================= F: Venecia =================
def palacio(par,x,y,w_,h,c,lado,sd=0):
    R=random.Random(sd); g=E(par,(x,y,0),(0,0,-PI/2 if lado>0 else PI/2)); p=mat(c,.9,var=.12,bump=.4,sc_=1.2); pi=mat('#efe6d3',.8); vi=mat('#2b3a44',.15); te=mat('#b0593a',.9,var=.2,sc_=2); al=mat('#4f5f3a',.95,bump=.8,sc_=6); cv=mat(R.choice(['#2f5f4a','#3f6f8a','#6a3a2a']),.7)
    box(p,w_,6,h,(0,3,h/2),par=g,bev=.02); box(al,w_+.02,6.02,2.9,(0,3,-1.4),par=g,bev=0); box(pi,w_+.1,.12,.25,(0,-.02,.1),par=g); box(pi,w_+.2,.3,.25,(0,-.05,h),par=g); mesh([(-w_/2-.3,-.4,h+.1),(w_/2+.3,-.4,h+.1),(w_/2+.3,3,h+1.3),(-w_/2-.3,3,h+1.3)],[(0,1,2,3)],te,g)
    n=max(2,int(w_/1.9)); nf=int((h-3)/2.9)+1
    for f in range(nf+1):
        for i in range(n):
            X=(i-(n-1)/2)*w_/n; zb=.5 if f==0 else 3.3+(f-1)*2.9
            if f and zb+2>h-.2: continue
            W=.85 if f else (1.2 if i==n//2 else .7); H_=1.5 if f else (2.1 if i==n//2 else 1.1); 
            box(pi,W+.25,.1,H_,(X,-.03,zb+H_/2),par=g); cyl(pi,(W+.25)/2,.1,(X,-.03,zb+H_),(PI/2,0,0),g,24); box(vi if f or i!=n//2 else cv,W,.06,H_,(X,-.07,zb+H_/2),par=g,bev=0); cyl(vi,W/2,.06,(X,-.07,zb+H_),(PI/2,0,0),g,24)
            if f==1: box(pi,W+.7,.5,.1,(X,-.25,zb-.1),par=g); [cyl(pi,.035,.55,(X+dx,-.45,zb+.2),par=g,seg=8) for dx in np.linspace(-W/2-.2,W/2+.2,7)]; box(pi,W+.7,.08,.08,(X,-.45,zb+.5),par=g)
            elif f: [box(cv,W*.48,.05,H_*.95,(X+s*(W*.78),-.1,zb+H_/2),par=g,bev=0) for s in(-1,1)]
    return g
def gondola(par=None):
    g=E(par); n=40; vs=[];fs=[]; m=7; l=8.5
    for i in range(n+1):
        u=i/n*2-1; f=max(.02,(1-abs(u)**2.6))**.8; z=.95*abs(u)**3.2
        for a in np.linspace(-1,1,m): vs.append((u*l/2,f*.68*a,z+.42*abs(a)**2.5*(1-.5*abs(u)**4)))
    for i in range(n):
        for j in range(m-1): a=i*m+j; fs.append((a,a+m,a+m+1,a+1))
    o=mesh(vs,fs,mat('#101214',.15,coat=1),g,smooth=True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.05; ro=mat('#a5182a',.8,bump=.3); oro=mat('#d9a33a',.2,.95); box(ro,1.0,.9,.16,(-.6,0,.42),par=g,bev=.05); box(ro,.14,.95,.7,(-1.1,0,.75),(0,-.2,0),g,bev=.05); tubo(mat('#c9ccd0',.25,.9),[(4.15,0,.85),(4.45,0,1.25),(4.4,0,1.7),(4.2,0,1.8)],.05,g); [box(mat('#c9ccd0',.25,.9),.28,.03,.05,(4.58,0,1.1+.11*k),par=g) for k in range(5)]; return g
def mbarro():
    if 'barro' in MC: return MC['barro']
    M,nt,b=_nt('barro'); Lk=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); vo=N(nt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=1.6); nz=N(nt,'ShaderNodeTexNoise',_Scale=2.5,_Detail=8); Lk(tc.outputs['Object'],nz.inputs['Vector']); mx=N(nt,'ShaderNodeMix',data_type='VECTOR'); mx.inputs[0].default_value=.12; Lk(tc.outputs['Object'],mx.inputs[4]); Lk(nz.outputs['Color'],mx.inputs[5]); Lk(mx.outputs[1],vo.inputs['Vector']); r=ramp(nt,vo.outputs['Distance'],[(0,'#2b2118'),(.05,'#5d4a36'),(.14,'#8d7757'),(1,'#9c8765')]); Lk(r,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75; r2=ramp(nt,vo.outputs['Distance'],[(0,0.),(.1,1.)]); bu=N(nt,'ShaderNodeBump',_Strength=.9,_Distance=.08); Lk(r2,bu.inputs['Height']); Lk(bu.outputs[0],b.inputs['Normal']); MC['barro']=M; return M
@esc(Tf0,Tf1)
def s_f0(f0,f1,ta,tb):
    cielo('dia',sem=8); sol((30,0,-16),4.8); area((0,-7,5),(0,3,-1),260,4,'#fff2e0'); cs=['#d99a6a','#c8674a','#e2c27a','#b9584a','#dfb08a','#c9a06a','#e6cfa6']; y=-6
    for i in range(7): W=[6.5,5.5,7.5,6,7,6.5,8][i]; y+=W; [palacio(None,s*4.4,y-W/2,W-.05,[8.5,11,9.5,12,9,11.5,10][(i+(s>0)*3)%7],cs[(i+(s>0)*2)%7],s,i*2+(s>0)) for s in(-1,1)]
    plano(mbarro(),9.5,70,(0,20,-2.55)); st=mat('#d9cdb4',.85,bump=.3)
    vs=[];fs=[]; n=20
    for i in range(n+1): a=PI*i/n; x=-4.6*math.cos(a); z=2.5*math.sin(a)**.8; vs+=[(x*.8,18,z*.95-1.2),(x*.8,21,z*.95-1.2),(x,18,max(0.05,z*1.05+.5)),(x,21,max(.05,z*1.05+.5))]
    for i in range(n): a=4*i; fs+=[(a,a+4,a+5,a+1),(a+2,a+3,a+7,a+6),(a,a+2,a+6,a+4),(a+1,a+5,a+7,a+3)]
    mesh(vs,fs,st); [tubo(st,[(-4.6*math.cos(a),y_,max(.05,2.5*math.sin(a)**.8*1.05+.5)+.75) for a in np.linspace(0,PI,25)],.09) for y_ in(18.1,20.9)]; [cyl(st,.07,.8,(-4.6*math.cos(a),18.1,max(.05,2.5*math.sin(a)**.8*1.05+.5)+.38)) for a in np.linspace(0,PI,19)]
    for x,yy in((-3.4,1.5),(3.3,4.5),(-3.3,9),(3.4,-.5)): cyl(mat('#f2efe6',.6),.09,5.6,(x,yy,.0)); [cyl(mat('#c8202e',.6),.094,.28,(x,yy,-2+k*.62)) for k in range(8)]; sph(mat('#d9a33a',.2,.95),.14,(x,yy,2.85),seg=16)
    G=gondola(); G.location=(.35,2.6,-2.5); G.rotation_euler=(.20,.02,-PI/2+.22); rm=lambda t:math.sin((t-ta)*9)
    p=Persona('Male_Adult_01'); p.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=10+t*30,loc=(.1,5.5,-1.95),rz=-.1,key=sus(.5),ov={'Spine1':(0,0,.12+.12*rm(t))},ik={'R':(-.45,5.05-.22*rm(t),-.75+.08*rm(t)),'L':(-.25,5.2-.22*rm(t),-.45+.08*rm(t))},puno={'R':1.2,'L':1.2})); re=E(); cyl(mat('#c9a06a',.6),.03,4.2,(0,0,0),par=re); box(mat('#c9a06a',.6),.2,.03,.9,(0,0,-2.3),par=re); mover(re,f0,f1,lambda t:(-.75,4.5-.1*rm(t),-1.15),lambda t:(-.55+.18*rm(t),-.35,0)); nubepolvo(f0,f1,ta+.35,(-1.3,3.2,-2.5),.6,6,c='#9c8765',dur=.9); nubepolvo(f0,f1,ta+1.05,(-1.3,3.2,-2.5),.6,6,c='#9c8765',sd=3,dur=.9)
    u=Persona('Male_Adult_12'); u.bake(f0,f1,lambda t:dict(a='m_sit_chair_idle_relaxed_01',f=30+t*30,loc=(.55,3.1,-2.42),rz=-.1+.25*math.sin(t*2),key=serio(.9)))
    q=ganso((-1.5,-.3,-2.53)); posg(q,f0,f1,lambda t:dict(loc=(-1.75+.9*(t-ta),-.1,-2.53),rz=1.3,an=t*14,cu=.25+.15*math.sin(t*7)))
    camara(f0,f1,ta,tb,[(0,(-1.9,-5.6,.5),(.25,4,-.7),27),(1,(-1.3,-3.6,-.1),(.15,4,-.7),27)],wi=(0,-60),wo=(0,55))
@esc(Tf1,Tg0)
def s_f1(f0,f1,ta,tb):
    cielo('dia',sem=8); sol((48,0,-40),4.8); R=random.Random(7); k=lambda t:ease((t-ta-.2)/.75); plano(msal('#eadfc4','#dccfae',.16),3000,3000,(0,0,-9)); wa=mmar('#2aa7bd'); g=E(); ho=mhormigon('#cbc5b7',.25); lathe(ho,[(92,-9),(86,-1),(86,2.5),(80,2.5),(80,-9)],par=g,seg=96); W=cyl(wa,80.5,.2,(0,0,0),par=g,seg=96); mover(W,f0,f1,lambda t:(0,0,lerp(-8.6,.4,k(t)))); cyl(mbarro(),81,.2,(0,0,-8.75),par=g,seg=96)
    cs=['#d99a6a','#c8674a','#e2c27a','#b9584a','#dfb08a','#e6cfa6']; te=['#b0593a','#a34e34','#bd6a48']
    for i in range(330):
        a=R.uniform(0,2*PI); r=62*math.sqrt(R.random()); x,y=r*math.cos(a)*1.0,r*math.sin(a)*.82
        if abs(x-22*math.sin(y*.055)-2)<5.5 or abs(y-9*math.sin(x*.07)+18)<2.4 or (x-4)**2+(y+34)**2<150: continue
        w_,d_,h=R.uniform(5,8.5),R.uniform(5,8.5),R.uniform(4,8.5); rz=R.choice([0,.1,-.12,.3]); b=E(g,(x,y,-1),(0,0,rz)); box(mat(cs[i%6],.9),w_,d_,h+9,(0,0,h/2-4.5),par=b,bev=0); mesh([(-w_/2-.3,-d_/2-.3,h),(w_/2+.3,-d_/2-.3,h),(w_/2+.3,d_/2+.3,h),(-w_/2-.3,d_/2+.3,h),(-w_/2,0,h+2),(w_/2,0,h+2)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],mat(te[i%3],.9),b)
    la=mat('#b5563c',.9); box(mat('#d8cdb8',.9),26,20,9.6,(4,-34,-4),par=g,bev=.1); t_c=E(g,(12,-36,.9)); box(la,5,5,34,(0,0,17),par=t_c); box(mat('#efe6d3',.8),5.4,5.4,6,(0,0,37),par=t_c); mesh([(-2.7,-2.7,40),(2.7,-2.7,40),(2.7,2.7,40),(-2.7,2.7,40),(0,0,50)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('#5f8f7a',.6),t_c); box(mat('#efe6d3',.8),15,11,9,(-3,-33,5),par=g); [sph(mat('#7f8f98',.5),r_,(x_,-33,10),g,24) for r_,x_ in((4.4,-3),(2.8,-9),(2.8,3))]
    for i in range(7): b=gondola(g); a=i*.9+.4; b.scale=(1.3,)*3; mover(b,f0,f1,lambda t,a=a:(72*math.cos(a+t*.05),72*math.sin(a+t*.05),lerp(-8.4,.5,k(t))),lambda t,a=a:(0,0,a+PI/2+t*.05))
    for i in range(26): a=2*PI*i/26; o=sph(mat('#eef7fa',.7),1,seg=8); mover(o,f0,f1,lambda t,a=a:(79*math.cos(a),79*math.sin(a),lerp(-4,.4,k(t))),None,lambda t:(2.5,2.5,2.2*(1-k(t))+.01))
    b=barco(None,40,'#8a5a4a',5); b.location=(-135,70,-9); b.rotation_euler=(.25,0,.7); b=barco(None,46,'#4a6a7a',6); b.location=(140,120,-9); b.rotation_euler=(-.22,0,2.2)
    camara(f0,f1,ta,tb,[(0,(-70,-180,128),(0,-2,-6),28),(1,(-20,-160,98),(0,-2,-2),28)],wi=(0,60),wo=(-60,0),mano=.08)
# ================= G: sal =================
def msal(a='#f4f3ef',b_='#d8d4c8',s=.55):
    k=('sal',a,s)
    if k in MC: return MC[k]
    M,nt,b=_nt('sal'); Lk=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); nz=N(nt,'ShaderNodeTexNoise',_Scale=1.2*s*2,_Detail=8); Lk(tc.outputs['Object'],nz.inputs['Vector']); mx=N(nt,'ShaderNodeMix',data_type='VECTOR'); mx.inputs[0].default_value=.1; Lk(tc.outputs['Object'],mx.inputs[4]); Lk(nz.outputs['Color'],mx.inputs[5]); vo=N(nt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=s); Lk(mx.outputs[1],vo.inputs['Vector']); r=ramp(nt,vo.outputs['Distance'],[(0,'#ffffff'),(.045,'#ffffff'),(.07,b_),(.3,a)]); Lk(r,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.7; h=ramp(nt,vo.outputs['Distance'],[(0,1.),(.05,.6),(.08,0.)]); bu=N(nt,'ShaderNodeBump',_Strength=.9,_Distance=.09); Lk(h,bu.inputs['Height']); n3=N(nt,'ShaderNodeTexNoise',_Scale=22,_Detail=6); Lk(tc.outputs['Object'],n3.inputs['Vector']); b2=N(nt,'ShaderNodeBump',_Strength=.25,_Distance=.02); Lk(n3.outputs[0],b2.inputs['Height']); Lk(b2.outputs[0],bu.inputs['Normal']); Lk(bu.outputs[0],b.inputs['Normal']); MC[k]=M; return M
def salar():
    cielo('dia',sem=17); sol((46,0,-38),4.3); plano(msal(),1600,1600); R=random.Random(3)
    for i in range(26): x,y=R.uniform(-30,30),R.uniform(4,70); s=R.uniform(.3,1.3); cyl(mat('#fbfbf8',.8,bump=.4),s,s*.8,(x,y,s*.35),seg=18,r2=.04)
@esc(Tg0,Tg1)
def s_g0(f0,f1,ta,tb):
    salar(); b=barco(None,46,'#9a4a34',3); b.location=(16,62,1.5); b.rotation_euler=(.24,.03,2.5); b=barca(None,'#2f7fc0'); b.location=(-4.6,9,.05); b.rotation_euler=(.4,0,.6)
    h=Persona(HE); h.bake(f0,f1,lambda t:(lambda k:dict(a='m_idle_look_around_01',f=10+t*28,loc=(-.75,0,0),rz=.25,key=serio(.9) if t>ta+.75 else sus(.3),ik={'R':(tuple(V((-1.2,-.3,.95)).lerp(V((-.68,-.28,1.5)),k)),1)},mano={}))(ease((t-ta-.35)/.25)-ease((t-ta-.95)/.25)))
    p=camello((0,0,0)); posc(p,f0,f1,lambda t:dict(loc=(3.4-1.5*(t-ta),2.4,0),rz=-PI/2,an=t*6.5,cu=.12*math.sin(t*6.5))); q=ganso((.55,-.35,0)); posg(q,f0,f1,lambda t:dict(rz=.3,cu=.95*ease(math.sin((t-ta)*7)*1.5+.3),pico=.3))
    camara(f0,f1,ta,tb,[(0,(.9,-6.6,1.55),(.15,1,1.25),27),(1,(.3,-5.6,1.45),(.1,1,1.25),27)],wi=(60,0),wo=(0,60))
@esc(Tg1,Th0)
def s_g1(f0,f1,ta,tb):
    salar(); tm=ta+.42; k=lambda t:ease((t-tm)/.35); ve=lambda t:None; g=E(None,(.25,-.5,0)); ver_=mat('#5fa83a',.6); sec=mat('#8a6a3a',.9)
    for m,s in((ver_,0),(sec,1)):
        v=E(g); pts=[(0,0,0),(.01,0,.15),(.0,.01,.3),(.02,0,.42)]; tubo(m,pts,.012,v); 
        for i in range(6): a=i*1.1; z=.12+i*.055; mesh([(0,0,z),(.09*math.cos(a)-.04*math.sin(a),.09*math.sin(a)+.04*math.cos(a),z+.06),(.2*math.cos(a),.2*math.sin(a),z+.07-.1*s),(.09*math.cos(a)+.04*math.sin(a),.09*math.sin(a)-.04*math.cos(a),z+.06)],[(0,1,2,3)],m,v)
        if not s: sph(mat('#ff5a7a',.5),.045,(.02,0,.45),v,14); [sph(mat('#ffb0c4',.6),.04,(.02+.06*math.cos(a),.06*math.sin(a),.45),v,12,(1,1,.5)) for a in np.linspace(0,2*PI,7)[:-1]]
        mover(v,f0,f1,None,lambda t,s=s:(0,1.25*k(t)*(1 if s else .6),0),lambda t,s=s:(1 if (k(t)>.45)==bool(s) else .0001))
    nubepolvo(f0,f1,tm+.28,(.42,-.5,.03),.25,6,c='#f4f3ef',dur=.5)
    rg=E(); re_=mat('#3f7f9a',.35,.3,coat=.4); cyl(re_,.12,.24,(0,0,0),par=rg,bev=.01); tubo(re_,[(.1,0,-.04),(.24,0,.06),(.34,0,.17)],.022,rg,radios=[1.2,.9,.8]); cyl(re_,.05,.03,(.36,0,.18),(0,.9,0),rg); tubo(re_,[(-.1,0,.1),(-.22,0,.08),(-.2,0,-.08),(-.11,0,-.1)],.013,rg); mover(rg,f0,f1,lambda t:(-.22,-.42,.78),lambda t:(0,.75,0))
    wa=mat('#bfe6f0',.05,coat=1); R=random.Random(1)
    for i in range(36): o=sph(wa,.010,seg=8); ph=i/36; a=R.uniform(-.05,.05); mover(o,f0,f1,lambda t,ph=ph,a=a:(lambda u:(.06+.22*u+a*u,-.42-.06*u+a,.70-.68*u*u))((t*2.2+ph)%1),None,lambda t:(1,1,2))
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=20,loc=(-.62,.0,-.32),rz=.75,ov={'Spine1':(0,0,.22),'Head':(0,0,.25),'L Thigh':(0,0,-.75),'R Thigh':(0,0,-.75),'L Calf':(0,0,1.3),'R Calf':(0,0,1.3)},key=sus(1) if t>tm+.1 else SO,ik={'R':(-.44,-.42,.86)},puno={'R':1.2})); q=ganso((.85,-.15,0)); posg(q,f0,f1,lambda t:dict(rz=-.95,cu=.35+.25*k(t),hu=.2))
    camara(f0,f1,ta,tb,[(0,(.55,-3.0,1.05),(.08,-.3,.62),30),(1,(.35,-2.35,.9),(.1,-.3,.55),30)],wi=(0,-60),wo=(0,-60)); foco(2.3,4)
# ================= H: el Atlántico empuja =================
def chorro(f0,f1,t0,x,y,z,n=46,v=26,s=3.,sd=0,caida=70):
    R=random.Random(sd); T_=2.1
    for i in range(n):
        o=puff(None,(0,0,0),1,'#f4fafc'); ph=i/n; dx,dz=R.gauss(0,.08),R.gauss(0,.05)
        def p(t,ph=ph,dx=dx,dz=dz): u=((t/T_+ph)%1)*T_; return (x+dx*v*u,y-v*u*(1-.10*u),max(-caida+2,z+dz*v*u-4.9*2.2*u*u))
        def e(t,ph=ph): u=((t/T_+ph)%1)*T_; return .0001 if (t-t0)<u or t<t0 else s*(.55+1.9*u/T_)
        mover(o,f0,f1,p,None,e)
@esc(Th0,Th1)
def s_h0(f0,f1,ta,tb):
    dia(12,d=(46,0,35)); g=presa(a0=-.45,a1=.45); plano(msal('#e6dcc0','#d6caa8',.6),1600,800,(0,-400,-99)); oceano(300,1.6,1.0,12,4,f0,f1,c='#0c4868',loc=(0,610,-3),vel=2,lejos='anillo'); b=barco(None,140,'#26527a',2); mover(b,f0,f1,lambda t:(-30+14*(t-ta),32,-1),lambda t:(0,.02*math.sin(t*3),0)); nr=mat('#26292c',.9)
    R=random.Random(2)
    for i in range(5):
        x0=R.uniform(-60,60); z0=R.uniform(-80,-25); pts=[]; 
        for k in range(9): pts.append((x0+R.uniform(-2.5,2.5)+k*1.2,0,z0-k*2.6))
        yy=lambda z: -10-(-z-14)*12/36 if z>-50 else -22-(-z-50)*24/50
        o=tubo(nr,[(x,-900+math.sqrt(max(0,(900+yy(z)-.1)**2-x*x)),z) for x,_,z in pts],.35,None,4,radios=[.3]+[1]*7+[.2]); tt=ta+.5+i*.3; mover(o,f0,f1,None,None,lambda t,tt=tt:1 if t>tt else .0001); chorro(f0,f1,tt+.05,x0,yy(z0)-1,z0,12,9,.7,i,99)
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=10+t*30,loc=(-1.1,-152,-98.95),rz=PI-.1,ov={'Head':(0,0,-.35),'Spine1':(0,0,-.15)})); q=ganso((.4,-152,-98.95)); posg(q,f0,f1,lambda t:dict(rz=PI+.1,cu=-.5,hu=-.5))
    camara(f0,f1,ta,tb,[(0,(.5,-157.2,-98.2),(0,-60,-58),23),(1,(.1,-159.5,-98.0),(0,-60,-54),23)],wi=(0,60),wo=(60,0),shake=lambda t:.03+.06*ease((t-ta-1)/.5))
@esc(Th1,Th2)
def s_h1(f0,f1,ta,tb):
    dia(12,d=(46,0,35)); g=presa(a0=-.45,a1=.45); plano(msal('#e6dcc0','#d6caa8',.3),1600,800,(0,-400,-99)); oceano(300,1.6,1.0,12,4,f0,f1,c='#0c4868',loc=(0,610,-3),vel=2,lejos='anillo'); R=900; gm=mat('#33414c',.5,.5)
    for i in range(-2,3):
        a=i*.030; x=880*math.sin(a); y=880*math.cos(a)-900; t0=ta-1.2+abs(i)*.65; box(mhormigon('#a9a497',.3),15,9,15,(x,y+1,-36),(0,0,-a),bev=.3); box(mat('#0d1216',.9),9,1,9,(x,y-3.8,-36),(0,0,-a),bev=0); o=box(gm,10,.8,10,(0,0,0)); mover(o,f0,f1,lambda t,x=x,y=y,t0=t0:(x,y-4.6,-36+10.5*ease((t-t0)/.2)),lambda t,a=a:(0,0,-a)); chorro(f0,f1,t0+.1,x,y-6,-38,60,38,5.5,i+5,99)
    plano(mmar('#3aa0b4'),420,300,(0,-240,-98.6)); nubepolvo(f0,f1,ta+.25,(0,-95,-96),45,18,c='#f4fafc',sd=3,dur=2,sube=.1)
    camara(f0,f1,ta,tb,[(0,(-150,-170,-30),(0,-32,-48),27),(1,(-125,-185,-42),(0,-36,-52),27)],wi=(-60,0),wo=(0,-60),shake=lambda t:.3)
@esc(Th2,Ti0)
def s_h2(f0,f1,ta,tb):
    cielo('noche',sem=3,fuerza=.5); sol((55,0,40),1.1,'#8fb0ff',2); g,at,me_=mapa(noche=(f0,f1,lambda t:-3+34*ease((t-ta-.1)/.75))); me_.location.z=-.32; area((0,0,1.5),(0,0,0),25,1,'#ffcf8a'); ho=mhormigon('#d6d1c4',3.); box(ho,.3,1.3,.5,(.05,0,.02)); sph(mat('#ffe9b0',.5,0,30),.06,(.05,0,.35),seg=10)
    camara(f0,f1,ta,tb,[(0,(-4.5,-3.8,6.5),(4.5,2.0,0),28),(1,(-2.0,-6.0,15),(8.5,3.5,0),28)],wi=(0,60),wo=(60,0),mano=.1)
# ================= I: el plan real =================
def despacho(mapa_=True):
    cielo('tarde',fuerza=.35); wd=mtex('hardwood2_diffuse.jpg',.35,.4,tint='#7a4a2e'); pa=mat('#3f5a4a',.85); plano(mtex('hardwood2_diffuse.jpg',.4,.35,tint='#8a5a3a'),12,12); box(pa,9,.2,3.6,(0,3.2,1.8),bev=0); box(wd,9,.12,1.15,(0,3.06,.57),bev=.02); [box(wd,.2,10,3.6,(x,0,1.8),bev=0) for x in(-3.6,3.6)]; box(mat('#e9dfcc',.9),9,9,.1,(0,0,3.6),bev=0); [box(wd,.1,.16,1.1,(x,3.0,.57)) for x in np.arange(-3.5,3.6,.7)]
    for x,z,w_,h in((-1.9,2.15,.9,1.1),(1.95,2.15,1.0,.8)): box(mat('#c9973a',.3,.8),w_+.14,.05,h+.14,(x,3.08,z)); box(mat('#d8c9a4',.9,var=.15),w_,.06,h,(x,3.06,z),bev=0); [tubo(mat('#4a5f7a',.8),[(x-w_*.4+w_*.8*k/12,3.02,z+.25*h*math.sin(k*.9+j)*.4-.2*j+.1) for k in range(13)],.006) for j in range(3)]
    for x in(-2.6,2.6): cyl(mat('#c9973a',.3,.8),.025,.3,(x,2.9,2.2)); sph(mat('#ffdca0',.5,0,10),.1,(x,2.9,2.4),seg=14); punto((x,2.6,2.4),45,.12,'#ffcf8a')
    area((0,-2.8,3.2),(0,.6,.9),230,2.2,'#fff3e2'); area((-3.2,-1,2.4),(0,.8,1),90,1.2,'#fff0dc')
def mesamapa(z=.86,s=.062): 
    wd=mtex('hardwood2_diffuse.jpg',.5,.3,tint='#6a3f28'); box(wd,2.9,1.65,.09,(0,.3,z-.06),bev=.02); [box(wd,.12,.12,z-.1,(x,y,(z-.1)/2)) for x in(-1.3,1.3) for y in(-.35,.95)]; g,at,me_=mapa(); g.scale=(s,)*3; g.location=(-1.24+5.9*s,.3-2*s,z+.045); box(mat('#c9973a',.3,.8),2.62,1.36,.05,(0,.3,z+.0)); return g,me_
@esc(Ti0,Ti1)
def s_i0(f0,f1,ta,tb):
    despacho(); g,me_=mesamapa(); put(me_,'location',list(range(f0,f1+1)),[(0,0,-.3*ease((f/FPS-ta-.3)/1.0)) for f in range(f0,f1+1)]); box(mat('#e8e2d4',.8),.02,.085,.05,(-1.24+5.9*.062,.3-2*.062,.925),bev=.003)
    p=Persona('Male_Adult_03'); p.bake(f0,f1,lambda t:dict(a='m_gestic_talk_excited_01',f=30+(t-ta)*30,loc=(-.25,1.55,0),rz=.1,key=SO,ov={'Spine1':(0,0,.12)}))
    for i,(n_,x,y,rz,a) in enumerate([('Business_Male_01',1.25,1.45,-.5,'m_gestic_thoughtful_01'),('Business_Male_04',-1.5,1.35,.6,'m_idle_neutral_03'),('Business_Male_02',.6,1.95,-.2,'m_gestic_talk_neutral_01')]): u=Persona(n_); u.bake(f0,f1,lambda t,x=x,y=y,rz=rz,a=a,i=i:dict(a=a,f=40+i*50+(t-ta)*30,loc=(x,y,0),rz=rz,ov={'Head':(0,0,.2)}))
    camara(f0,f1,ta,tb,[(0,(-1.0,-2.3,2.75),(0,.75,1.05),27),(1,(-.15,-1.9,2.5),(0,.75,1.08),27)],wi=(-60,0),wo=(0,55))
@esc(Ti1,Ti2)
def s_i1(f0,f1,ta,tb):
    luzmapa(); g,at,me_=mapa(nb=(20,48)); k=lambda t:ease((t-ta-.15)/1.1); mover(me_,f0,f1,lambda t:(0,0,-.55*k(t))); ho=mhormigon('#d6d1c4',3.); pr=E(None,(.05,-.05,0)); box(ho,.3,1.3,.75,(0,0,-.05),par=pr,bev=.02); [box(mat('#8d4a38',.8),.18,.1,.12,(0,(i-2)*.28,.38),par=pr) for i in range(5)]
    camara(f0,f1,ta,tb,[(0,(-8,-7.5,8.5),(5,.8,0),29),(1,(-3.5,-9.5,12.5),(7.5,2.2,0),29)],wi=(0,-60),wo=(-60,0),mano=.1)
@esc(Ti2,Tj0)
def s_i2(f0,f1,ta,tb):
    despacho(); d=(tb-ta-.1)/6; dd=lambda t:int(cl((t-ta)/d,0,5.99)); ca=E(None,(1.25,2.3,0),(0,0,-.35)); wd=mat('#6a3f28',.6); [tubo(wd,[(x,0,0),(x*.25,.12,2.1)],.025,ca) for x in(-.55,.55)]; box(mat('#efe6cf',.9,var=.06),1.25,.04,.9,(0,-.05,1.45),(-.08,0,0),ca); gt=E(ca,(-.42,-.085,1.42),(PI/2-.08,0,0)); gt.scale=(.028,)*3; mapa(gt)
    p=Persona('Male_Adult_03'); A=['m_gestic_talk_excited_01','m_gestic_presentation_left_01','m_gestic_talk_neutral_01','m_gestic_shrug_01','m_gestic_talk_excited_01','m_idle_neutral_01']; p.bake(f0,f1,lambda t:(lambda q:dict(a=A[q],f=40+((t-ta)%d)*32+q*9,loc=(.15+.12*math.sin(q*2),2.15,0),rz=[.15,-.1,.2,0,-.15,.1][q],key=SO if q<4 else sus(.4)))(dd(t)))
    N_=['Business_Male_01','Business_Male_02','Business_Female_04','Business_Male_04','Male_Adult_13']; X=[(-1.25,-.1),(-.45,-.25),(.45,-.2),(1.25,0),(-.85,.75)]
    for i,n_ in enumerate(N_):
        x,y=X[i]; u=Persona(n_); f_='Female' in n_; sale=[1,3,2,4,5][i]; u.bake(f0,f1,lambda t,i=i,x=x,y=y,f_=f_:dict(a=(['f_idle_waiting_01','f_idle_look_around_01','f_idle_yawn_01'] if f_ else ['m_idle_neutral_01','m_idle_look_around_01','m_idle_yawn_01'])[(dd(t)+i)%3],f=40+dd(t)*37+((t-ta)%d)*30,loc=(x,y,0),rz=PI-.15*x)); 
        for o in u.me: ver(o,f0,f1,lambda t,sale=sale:dd(t)<sale)
    q=ganso((.55,.55,0)); posg(q,f0,f1,lambda t:dict(rz=PI-.1,cu=-.15+(.9 if dd(t)==5 else 0)*.0,cy=.3*math.sin(dd(t)*2.)))
    camara(f0,f1,ta,tb,[(0,(-.9,-3.3,1.95),(.1,1.5,1.25),27),(1,(.3,-2.6,1.75),(.15,1.6,1.25),27)],wi=(60,0),wo=(0,60))
# ================= J: el fallo =================
def pared(hueco=True):
    """pared de bloques con un hueco en (0,0,.62)"""
    R=random.Random(4); bl=[mat(c_,.9,var=.12,bump=.6,sc_=5) for c_ in('#b9b4a8','#a8a397','#c6c1b5')]; W,H=.62,.31
    box(mat('#77736a',.95),16,.5,9,(0,.45,4.6),bev=0) if not hueco else None
    for k in range(18):
        for i in range(-9,10):
            x=i*W+(W/2 if k%2 else 0); z=.155+k*H
            if k==2 and i==0: continue
            box(bl[R.randrange(3)],W-.02,.45+R.uniform(-.015,.015),H-.02,(x,.25,z),bev=.015)
    m=mat('#8a867c',.95); 
    for sx,sz,w_,h in((0,6.2,14,0),): pass
    for x0,x1,z0,z1 in((-8,-.31,0,9),(.31,8,0,9),(-.31,.31,0,.62),(-.31,.31,.93,9)): box(m,x1-x0,.36,z1-z0,((x0+x1)/2,.26,(z0+z1)/2),bev=0)
def tubagua(f0,f1,on,v=7.5,r=.1,orig=(0,0,.775),sd=0):
    k='tubagua'
    if k not in MC:
        M,nt,b=_nt(k); Lk=nt.links.new; b.inputs['Base Color'].default_value=hx('#8fd0e4'); b.inputs['Roughness'].default_value=.08; b.inputs['Coat Weight'].default_value=1; tc=N(nt,'ShaderNodeTexCoord'); va=N(nt,'ShaderNodeValue'); mp=N(nt,'ShaderNodeMapping'); cb=N(nt,'ShaderNodeCombineXYZ'); Lk(va.outputs[0],cb.inputs[1]); Lk(cb.outputs[0],mp.inputs['Location']); mp.inputs['Scale'].default_value=(5,1.2,5); Lk(tc.outputs['Object'],mp.inputs['Vector']); nz=N(nt,'ShaderNodeTexNoise',_Scale=2.2,_Detail=6); Lk(mp.outputs[0],nz.inputs['Vector']); Lk(ramp(nt,nz.outputs[0],[(.35,'#5fb4d0'),(.55,'#bfe6f0'),(.66,'#ffffff')]),b.inputs['Base Color']); bu=N(nt,'ShaderNodeBump',_Strength=.9,_Distance=.06); Lk(nz.outputs[0],bu.inputs['Height']); Lk(bu.outputs[0],b.inputs['Normal']); put(nt,f'nodes["{va.name}"].outputs[0].default_value',[f0,f1],[f0/FPS*v*1.2,f1/FPS*v*1.2]); MC[k]=M
    T_=min(.95,(v*0+math.sqrt(2*orig[2]/9.8))); us=np.linspace(-.03,T_,16); o=tubo(MC[k],[(orig[0],orig[1]-v*u,orig[2]-4.9*u*abs(u)) for u in us],r,None,10,radios=[1+.9*max(0,u)/T_ for u in us]); mover(o,f0,f1,None,None,lambda t:1 if on(t) else .0001); return o
def chorro2(f0,f1,on,n=90,sd=1,orig=(0,0,.775),v=7.5,s=.085,c='#dff2f8'):
    R=random.Random(sd); wa=mat('#cfeaf3',.05,coat=1); T_=.75; tubagua(f0,f1,on,v,.10 if s<.1 else .15,orig); s*=.75
    for i in range(n):
        o=puff(None,(0,0,0),1,'#e4f4f9') if i%4==0 else sph(wa,1,seg=8); ph=i/n; d=V((R.gauss(0,.05),-1,R.gauss(.02,.045)))
        def p(t,ph=ph,d=d): u=((t/T_+ph)%1)*T_; x=V(orig)+d*v*u+V((0,0,-4.9*u*u)); x.z=max(.03,x.z); return tuple(x)
        def e(t,ph=ph,i=i): u=((t/T_+ph)%1)*T_; return .0001 if not on(t-u) else (s*(1+2.6*u/T_) if i%4==0 else s*.42)
        mover(o,f0,f1,p,None,e)
def obra():
    cielo('dia',sem=12); sol((40,0,-42),4.6); plano(mat('#a39a88',.9,var=.15,bump=.5,sc_=2),60,60)
def charco(f0,f1):
    for x,y,a,b_ in((0,-2.9,.75,1.0),(.45,-3.6,.6,.7),(-.5,-2.4,.45,.5)): o=cyl(mat('#6e675a',.12,coat=.5),1.0,.010+.002*a,(x,y,.006),seg=40); o.scale=(a,b_,1)
@esc(Tj0,Tj1)
def s_j0(f0,f1,ta,tb):
    obra(); pared(); chorro2(f0,f1,lambda t:True); charco(f0,f1); h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_scratch_head_01',f=25+(t-ta)*34,loc=(-.95,-.75,0),rz=.95+.2*math.sin(t*2),key=serio(.7),ov={'Spine1':(0,0,.1)})); q=ganso((.95,-.9,0)); posg(q,f0,f1,lambda t:dict(rz=-.9,cu=.1+.1*math.sin(t*8),hy=0))
    ca=E(None,(1.55,-.35,0)); box(mat('#5f6670',.5,.4),.7,.5,.3,(0,0,.45),par=ca,bev=.03); [box(mat('#b9b4a8',.9,bump=.5),.0001,.0001,.0001,par=ca,bev=0)]; cyl(mat('#1c1e20',.7),.17,.1,(0,-.35,.17),(PI/2,0,0),ca); tubo(mat('#8a5a36',.7),[(-.2,.2,.35),(-.2,1.1,.55)],.02,ca); tubo(mat('#8a5a36',.7),[(.2,.2,.35),(.2,1.1,.55)],.02,ca)
    camara(f0,f1,ta,tb,[(0,(.9,-5.4,1.75),(-.1,0,1.1),28),(1,(.35,-4.7,1.65),(-.1,0,1.1),28)],wi=(0,-60),wo=(60,0))
def hormigonera(par,loc,rz=0,c='#e8a01c',f0=1,f1=2):
    g=E(par,loc,(0,0,rz)); ca=mat(c,.4,coat=.5); ne=mat('#1b1e21',.6); cr=mat('#c9ced3',.25,.9); wh=mat('#eef0f1',.45); box(ne,7.6,1.0,.3,(0,0,.95),par=g); box(ca,1.8,2.3,2.0,(3.0,0,1.95),par=g,bev=.15); box(mat('#14212b',.08),.06,1.9,.85,(3.9,0,2.35),par=g,bev=.02); [box(mat('#14212b',.08),.9,.05,.75,(3.1,s*1.14,2.35),par=g,bev=.02) for s in(-1,1)]; box(cr,.15,2.2,.35,(3.95,0,1.05),par=g); [cyl(mat('#fff6d8',.3,0,2),.14,.06,(3.95,s*.85,1.45),(0,PI/2,0),g,18) for s in(-1,1)]
    d=E(g,(-.9,0,2.45),(0,math.radians(-102),0)); t=lathe(wh,[(0,-2.0),(.55,-2.0),(1.2,-.9),(1.3,.1),(1.05,1.1),(.55,2.0),(.45,2.1),(0,2.1)],par=d,seg=40); rr=E(d); [tubo(mat('#d8402e',.5),[((1.34-.34*abs(u)**2.2)*math.cos(a0+u*2.4),(1.34-.34*abs(u)**2.2)*math.sin(a0+u*2.4),u*1.7) for u in np.linspace(-1,1,26)],.05,rr) for a0 in(0,2.09,4.19)]; mover(rr,f0,f1,None,lambda t:(0,0,t*3)); 
    for x in(2.7,-.9,-2.4): [cyl(ne,.52,.34,(x,s*.95,.52),(PI/2,0,0),g,30,bev=.05) for s in(-1,1)]; [cyl(cr,.25,.36,(x,s*.96,.52),(PI/2,0,0),g,20) for s in(-1,1)]
    ch=E(g,(-3.5,0,1.7)); mesh([(0,-.25,.25),(0,0,.05),(0,.25,.25),(-1.25,-.25,-.55),(-1.25,0,-.75),(-1.25,.25,-.55)],[(0,1,4,3),(1,2,5,4)],cr,ch); return g
@esc(Tj1,Tj2)
def s_j1(f0,f1,ta,tb):
    obra(); g=presa(a0=-.3,a1=.3,par=None); g.location=(0,210,96); cs=['#e8a01c','#d8402e','#2f7fc0','#3f8f5a']
    for i in range(16): hormigonera(None,(3.6,2.5+i*3.5,0),PI,cs[i%4],f0,f1)
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_gestic_shrug_01',f=cl((t-ta-.15)*36,0,60),loc=(-2.6,.2,0),rz=-.35,key=serio(1))); q=ganso((-1.5,-.3,0)); posg(q,f0,f1,lambda t:dict(rz=.9-1.3*ease((t-ta-.7)/.25),cu=-.15))
    camara(f0,f1,ta,tb,[(0,(-6.6,-6.0,3.3),(-.9,4,1.4),26),(1,(-5.6,-5.0,2.5),(-1.2,4,1.45),26)],wi=(-60,0),wo=(0,60))
@esc(Tj2,Tfin+.2)
def s_j2(f0,f1,ta,tb):
    obra(); pared(); charco(f0,f1); t1=ta+.95; t2=Tfin-.85; on=lambda t: t<t1 or t>t2; chorro2(f0,f1,on,110,1,v=7.5); chorro2(f0,f1,lambda t:t>t2,70,7,v=10,s=.14); k=lambda t:ease((t-t1+.32)/.3)
    def gp(t):
        if t<t1: u=k(t); x,y,z=V((1.05,-1.0,0)).lerp(V((.0,-.07,.60)),u); z+=.35*math.sin(PI*u)
        elif t<t2: x,y,z=0,-.07+.02*math.sin(t*60)*ease((t-t2+.55)/.3),.60
        else: u=t-t2; x,y,z=.10*u,-.07-6.2*u,.60+2.3*u-3.2*u*u
        return (x,y,z)
    q=ganso((0,0,0),esc=1.55); posg(q,f0,f1,lambda t:dict(loc=gp(t),rz=lerp(1.0,0,k(t)) if t<t2 else 0,rx=(-(t-t2)*3.0 if t>t2 else 0),cu=-.05 if t<t2 else .3*math.sin(t*40),al=(1.1+.5*math.sin(t*40) if t>t2 else 0),pico=0 if t<t2-.45 else .75,cy=.25*math.sin(t*4)*(t1<t<t2-.5),al2=0))
    h=Persona(HE); h.bake(f0,f1,lambda t:(lambda r,s:dict(a='m_idle_neutral_01',f=20+t*25,mix=('m_gestic_shrug_01',cl((t-ta)*34,0,45),1-ease((t-t1)/.2)),loc=(-.88,-.5,0),rz=.75+.25*r,key=(serio(.6) if t<t1 else SO if t<t2 else sus(1.2)),ov={'Spine1':(0,0,.12*s)},ik={'R':((-.72,-.95,1.32),r*(1-s)),'L':((-.5,-.85,1.25),0)} if r*(1-s)>.01 else {}))(ease((t-t1-.15)/.2),ease((t-t2)/.15)))
    camara(f0,f1,ta,tb,[(0,(.5,-4.7,1.6),(-.25,0,1.0),29),(.4,(.2,-4.1,1.4),(-.27,0,.98),29),(1,(.1,-3.9,1.35),(-.27,0,.98),29)],wi=(0,-60),shake=lambda t:.35*ease((t-t2+.5)/.4)+1.0*math.exp(-3*max(0,t-t2))*(t>t2))
