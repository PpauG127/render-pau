# ¿Cómo subes al espacio en ascensor? — escenas
import base,json
from base import *
from base import _nt
T=json.load(open(D+'/asc.timing.json')); L=T['lines']; DUR=T['dur']
def c(i,j=0): return L[i]['cuts'][j]
def w(i,s,n=0): return [t for a,t in zip(L[i]['words'],L[i]['wt']) if a.strip('.,!?').lower()==s][n]
SO={'AK_44_MouthSmileLeft':.9,'AK_45_MouthSmileRight':.9}
def sus(k=1): return {'AK_25_JawOpen':.45*k,'AK_21_EyeWideLeft':.9*k,'AK_22_EyeWideRight':.9*k,'AK_03_BrowInnerUp':.9*k,'AK_04_BrowOuterUpLeft':.8*k,'AK_05_BrowOuterUpRight':.8*k}
def serio(k=1): return {'AK_30_MouthFrownLeft':.7*k,'AK_31_MouthFrownRight':.7*k,'AK_01_BrowDownLeft':.5*k,'AK_02_BrowDownRight':.5*k,'AU_41_LidDroop':.55*k}
HE='Construction_Male_08'
def dia(sem=3,k='dia',e=4.5,d=(48,0,-35)): cielo(k,sem=sem); sol(d,e)
def plaza(c='#a9a49a',t=200):
    M=mtex('brick_bump.jpg',.12,.85,tint='#b9b2a4',bumpf='brick_bump.jpg',bs=.25); plano(M,t,t)
def cesped(t=400): plano(mtex('grasslight-big.jpg',.35,.9),t,t)
def cabina(par=None,loc=(0,0,0),letrero='SPACE',puertas=0):
    """ascensor de cristal 2.2 x 2 x 2.7"""
    g=E(par,loc); ac=mat('#b9bec4',.28,.85,bump=.15,sc_=3); ne=mat('#1d2126',.4,.3); wd=mtex('hardwood2_diffuse.jpg',.6,.45); vi=mat('#cfe6ee',.03,0,o=.12,spec=1)
    box(ac,2.3,2.1,.16,(0,0,.0),par=g); box(mtex('hardwood2_diffuse.jpg',.8,.35,tint='#8a7a6a'),2.1,1.9,.03,(0,0,.09),par=g,bev=0); box(ac,2.3,2.1,.2,(0,0,2.72),par=g); box(wd,2.1,.05,2.5,(0,.98,1.35),par=g); 
    for x in(-1.1,1.1):
        for y in(-1,1): box(ac,.1,.1,2.6,(x,y,1.36),par=g)
        box(vi,.03,1.9,2.5,(x,0,1.36),par=g,bev=0); box(ac,.06,1.9,.06,(x*.97,0,1.05),par=g)
    box(ac,2.0,.05,.05,(0,.9,1.05),par=g); box(mat('#dfe6ea',.1,.9),1.5,.02,1.1,(0,.95,1.75),par=g)
    for x in(-.6,.6): cyl(mat('#fff4dd',.5,0,9),.13,.02,(x,0,2.61),par=g)
    punto((0,-.2,2.3),60,.3,'#fff0d8',g); box(ne,1.7,.14,.42,(0,-1.06,3.06),par=g); texto(letrero,mat('#ffb21e',.5,0,7),.3,(0,-1.14,3.06),par=g); box(ac,.5,.5,.3,(0,0,2.95),par=g)
    box(ne,.24,.04,.6,(.82,.94,1.3),par=g); [cyl(mat('#ffb21e' if k==0 else '#e8ebee',.5,0,5 if k==0 else .4),.035,.02,(.78+.08*(k%2),.915,1.5-.1*(k//2)),(PI/2,0,0),g,12) for k in range(8)]
    for s in(-1,1): 
        p=E(g); box(mat('#e8f4f8',.02,0,o=.05,spec=.6),1.0,.03,2.45,(0,-1.0,1.36),par=p,bev=0); box(ac,.05,.05,2.45,(-s*.48,-1.0,1.36),par=p); p.location=(s*(.5+.0*puertas),0,0); g['p%d'%s]=p.name
    return g
def maleta(par,loc,rz=0,c='#c8452e'): 
    g=E(par,loc,(0,0,rz)); m=mat(c,.45,bump=.2); box(m,.48,.2,.62,(0,0,.38),par=g,bev=.05); [box(m,.49,.02,.03,(0,-.1,.2+.12*i),par=g) for i in range(4)]; [cyl(mat('#22252a'),.035,.04,(x,0,.035),(0,PI/2,0),g,14) for x in(-.18,.18)]; tubo(mat('#aeb3b8',.3,.8),[(-.1,0,.68),(-.1,0,1.0),(.1,0,1.0),(.1,0,.68)],.012,g); return g
def gancho(par=None,esc=1):
    g=E(par); g.scale=(esc,)*3; m=mat('#d8a01a',.4,.4,bump=.3); ac=mat('#8b9098',.3,.9); pts=[(0,0,.42),(0,0,.2)]+[(.17*math.cos(a)-.0,0,.02-.17+.17*math.sin(a)) for a in np.linspace(PI/2,-PI*.92,16)]; tubo(m,pts,.05,g,radios=[1.1,1.25]+[1.35-.06*i for i in range(16)]); cyl(ac,.09,.16,(0,0,.5),par=g); return g
ESC=[]
def esc(a,b): return lambda f: ESC.append((a,b,f)) or f
t_=dict(a0=0,a1=c(0,1)-.07,a2=c(1)-.07,a3=c(1,1)-.06,b0=c(2)-.07,b1=c(2,1)-.07,c0=c(3)-.07,c1=c(3,1)-.07,d0=c(4)-.07,d1=c(4,1)-.07,e0=c(5)-.07,e1=c(5,1)-.07,f0=c(6)-.07,f1=w(6,'snaps')-.1,g0=c(7)-.07,g1=c(7,1)-.06,g2=c(7,2)-.06,h0=c(8)-.07,h1=c(8,1)-.07,h2=c(8,2)-.07,i0=c(9)-.07,i1=c(9,1)-.06,i2=c(9,2)-.07,i3=c(9,3)-.06,j0=c(10)-.07,j1=c(10,1)-.07,k0=c(11)-.07,k1=c(11,1)-.07,l0=c(12)-.07,l1=c(12,1)-.07,l2=c(12,2)-.07,m0=c(13)-.07,m1=c(13,1)-.07,m2=c(13,2)-.07,m3=c(13,3)-.1,fin=DUR)
globals().update(t_)
@esc(a0,a1)
def s_a0(f0,f1,ta,tb):
    dia(3); plaza(); ciudad(45,16,2); [arbol((x,y,0),h,sd=i) for i,(x,y,h) in enumerate([(-7,14,6),(8,16,7),(-13,22,8),(14,25,8)])]
    ac=mat('#8e959d',.35,.8); box(mat('#8f8b84',.9,bump=.3),4.6,4.0,.14,(0,0,.07)); [box(mat('#f2c21a') if i%2 else mat('#1f2226'),.3,.05,.145,(-2.1+i*.3,-1.98,.07),bev=0) for i in range(15)]
    sube=lambda t: 0 if t<1.12 else 38*(t-1.12)**2
    g=cabina(None,(0,0,.24)); mover(g,f0,f1,lambda t:(0,0,.24+sube(t)+.015*math.sin(t*60)*(.9<t<1.12)))
    for s in(-1,1): p=bpy.data.objects[g['p%d'%s]]; mover(p,f0,f1,lambda t,s=s:(s*lerp(1.02,.5,ease((t-.62)/.3)),0,0))
    cablever((0,0,3.2),(0,0,300),.05,paso=.6,par=None); [cable(None,0,300,.03,x,1.15) for x in(-1.05,1.05)]
    h=Persona(HE,(0,0,.33),.15); h.bake(f0,f1,lambda t:dict(a='m_idle_look_around_01',f=10+t*26,loc=(-.36,-.3,.34+sube(t)),rz=.12,key=SO if t<1.0 else sus(),ov={'Head':(0,0,0)}))
    q=ganso((.55,-.25,.34),.1); posg(q,f0,f1,lambda t:dict(loc=(.5,-.45,.34+sube(t)),rz=-.35+.5*ease((t-.5)/.3),cu=-.1+.12*math.sin(t*7),pico=.5*(t>1.1),al2=1.2*abs(math.sin(t*20))*(t>1.1)))
    ml=maleta(None,(-.8,-.45,.34),.2); mover(ml,f0,f1,lambda t:(-.84,.25,.34+sube(t)))
    for o in ['Female_Adult_01','Male_Adult_04','Business_Male_01']:
        i=['Female_Adult_01','Male_Adult_04','Business_Male_01'].index(o); q=Persona(o,([-2.6,2.5,3.3][i],[1.6,1.9,.6][i],0),[.9,-.8,-1.1][i]); q.bake(f0,f1,lambda t,i=i:dict(a=['f_idle_look_around_01','m_idle_look_around_01','m_idle_neutral_01'][i],f=20+t*30,ov={'Head':(0,0,.5*ease((t-1.15)/.3))}))
    nubepolvo(f0,f1,1.12,(0,0,.2),2.0,12,sd=1)
    camara(f0,f1,ta,tb,[(0,(.9,-5.6,1.6),(0,0,1.72),27),(.5,(.3,-4.5,1.45),(0,0,1.72),27),(.66,(.25,-4.4,1.2),(0,0,2.6),27),(1,(.25,-4.9,1.0),(0,0,9),25)],wo=(0,45),shake=lambda t:.8*math.exp(-3*(t-1.12)) if t>1.12 else 0)
def carrete(par,loc,rz,R=1.9,an=1.5,lleno=1,m=None):
    g=E(par,loc,(0,0,rz)); wd=mtex('hardwood2_diffuse.jpg',.5,.75,tint='#c9a578',bumpf='hardwood2_bump.jpg'); ac=mat('#8b9098',.35,.9)
    for s in(-1,1): cyl(wd,R,.14,(0,s*(an/2+.07),R),(PI/2,0,0),g,56,bev=.02); cyl(mat('#5b4630',.8),R*.3,.17,(0,s*(an/2+.07),R),(PI/2,0,0),g,36,bev=.02); [cyl(ac,.05,.2,(R*.75*math.cos(a),s*(an/2+.07),R+R*.75*math.sin(a)),(PI/2,0,0),g,10) for a in np.linspace(0,2*PI,9)[:8]]
    cyl(wd,R*.35,an,(0,0,R),(PI/2,0,0),g,40)
    if lleno:
        r=R*.82*lleno; n=int(an/.115); [add_t(m or mat('#8d939b',.35,.9),r,.06,(0,-an/2+.06+i*.115,R),g) for i in range(n)]; cyl(mat('#54595f',.5,.8),r*.99,an,(0,0,R),(PI/2,0,0),g,56)
    return g
def add_t(m,R,r,loc,par,rot=(PI/2,0,0)): return tubo2(m,R,r,loc,par,rot)
def tubo2(m,R,r,loc,par,rot):
    o=tubo(m,[(R*math.cos(a),R*math.sin(a),0) for a in np.linspace(0,2*PI,73)[:-1]],r,par,6,True,loc); o.rotation_euler=rot; return o
@esc(a1,a2)
def s_a1(f0,f1,ta,tb):
    dia(5); cesped(); ciudad(150,14,4,hm=60,ancho=200); [arbol((x,y,0),h,sd=i) for i,(x,y,h) in enumerate([(-9,20,7),(-14,28,9),(10,24,8),(17,30,9),(3,34,8)])]
    carrete(None,(1.0,1.3,0),.5); R=random.Random(3); pts=[(-.3,.3,.06)]; x,y=-.3,.3
    for k in range(60): a=k*.35; pts.append((-1.9+(1.15-.008*k)*math.cos(a),-.2+(.8-.006*k)*math.sin(a),.06+.0035*k))
    tubo(mat('#8d939b',.35,.9),pts,.055)
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_gestic_presentation_left_01',f=40+(t-ta)*34,loc=(-.55,-.55,0),rz=.15,key=SO))
    q=ganso((0,0,0)); posg(q,f0,f1,lambda t:dict(loc=(1.0-.25,1.3-.4,3.56+.05*abs(math.sin(t*6))),rz=-.3,cu=.25*math.sin(t*6),cy=.5*math.sin(t*2.5),pico=.4*max(0,math.sin(t*12))))
    camara(f0,f1,ta,tb,[(0,(-2.4,-6.2,1.0),(.1,.5,1.7),27),(1,(-.6,-5.9,1.3),(.2,.5,1.85),27)],wi=(0,-45),wo=(-70,0))
@esc(a2,a3)
def s_a2(f0,f1,ta,tb):
    dia(8); cesped(); d=tb-ta
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_cheer_03',f=18+(t-ta)*30,loc=(-.35,0,0),rz=.1,key=sus(.7),ov={'Head':(0,0,.35)}))
    q=ganso((.65,-.1,0),.2); posg(q,f0,f1,lambda t:dict(rz=.2,cu=-.5,hu=-.5))
    g=gancho(None,1.5); z=lambda t: 1.9+13*ease(cl((t-ta-.12)/(d-.25)))**.8; mover(g,f0,f1,lambda t:(.1+.2*math.sin(t*3),.6,z(t)),lambda t:(0,.5*math.sin(t*8),t*3)); 
    cb=E(); cablever((0,0,0),(0,0,16),.045,par=cb); mover(cb,f0,f1,lambda t:(.1+.2*math.sin(t*3),.6,z(t)-15.2))
    camara(f0,f1,ta,tb,[(0,(.5,-4.3,.35),(0,0,1.9),22),(1,(.35,-3.6,.3),(.05,.3,6.5),22)],wi=(70,0),wo=(0,0))
@esc(a3,b0)
def s_a3(f0,f1,ta,tb):
    dia(8); cesped(); d=tb-ta; [arbol((x,y,0),h,sd=i) for i,(x,y,h) in enumerate([(-6,14,6),(7,17,7),(0,24,8)])]; ti=ta+.36
    g=gancho(None,1.5); z=lambda t: .42 if t>=ti else .42+ (ti-t)*22+4*(ti-t)**2; mover(g,f0,f1,lambda t:(.62,-.5,z(t)+.12*max(0,math.sin((t-ti)*16))*math.exp(-6*max(0,t-ti))),lambda t:(0,.3+(.0 if t>=ti else (ti-t)*4),.4))
    m=mat('#8d939b',.35,.9); pts=[(.62,-.5,1.0)]+[(.62+.5*math.sin(k*.5)*min(1,k/6),-.5+.35*math.cos(k*.43)*min(1,k/6)-.1,max(.06,1.0-.16*k)+.012*k) for k in range(1,46)]; cb=tubo(m,pts,.045); mover(cb,f0,f1,lambda t:(0,0,z(t)-.42))
    nubepolvo(f0,f1,ti,(.62,-.5,.05),.9,9,c='#8d7f58',sd=4,dur=.9); chispas(f0,f1,ti,(.62,-.5,.05),26,3,mat('#4b7a2a',.8),.03,2,dur=.8,ab=.7)
    h=Persona(HE); h.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=30,mix=('m_gestic_shrug_01',8+(t-ti)*30,ease((t-ti)/.12)),loc=(-.45,0,0),rz=.1-.35*ease((t-ti)/.12),key=sus(ease((t-ti)/.08)),ov={'Spine1':(0,0,-.25*math.exp(-5*max(0,t-ti))*(t>ti))}))
    q=ganso((1.35,.1,0),-.4); posg(q,f0,f1,lambda t:dict(loc=(1.35+.3*ease((t-ti)/.2),.1,.35*max(0,math.sin((t-ti)*9))*(0<t-ti<.35)),rz=-.5,cu=-.3,pico=.6*(t>ti),al2=1.3*abs(math.sin(t*25))*(ti<t<ti+.5)))
    camara(f0,f1,ta,tb,[(0,(.5,-4.2,1.2),(.1,0,1.25),27),(1,(.35,-3.7,1.2),(.15,0,1.1),27)],wo=(0,70),shake=lambda t:1.5*math.exp(-7*(t-ti)) if t>ti else 0)
def espacio(d=(70,0,-60),e=5.5): cielo('espacio'); sol(d,e,'#fff8ee',.3); sol((110,0,d[2]+170),.35,'#8fb8ff',20)
def mcab(e=.9): return mat('#e9edf2',.4,.2,e)
@esc(b0,b1)
def s_b0(f0,f1,ta,tb):
    espacio((58,0,-28)); tierra(60,(0,120,-75),(.2,0,1.3)); g=satelite(None,(0,0,0)); mover(g,f0,f1,lambda t:(0,0,.08*math.sin(t*1.5)),lambda t:(.05*math.sin(t),.03,-.25+.12*(t-ta))); cb=cablever((0,0,-1.3),(0,20,-90),.07,paso=.9,m=mcab(.25))
    camara(f0,f1,ta,tb,[(0,(-6.5,-9.5,3.6),(0,0,.4),30),(1,(-3.0,-10.5,1.2),(0,0,-1.2),28)],wi=(0,-70),wo=(0,-60))
def globo(f0,f1,ta,ph=0,vel=.35,Rk=42,largo=None,esp=.035,sat=1,roca=False,tb=None):
    """tierra giratoria con cable ecuatorial; devuelve grupo giratorio (R tierra=10; GEO real=66 -> aquí Rk)"""
    e=tierra(10,(0,0,0),(0,0,0)); gi=E(); mover(gi,f0,f1,None,lambda t:(0,0,ph+vel*(t-ta))); e.parent=gi; e.rotation_euler=(0,0,2.2); return gi
@esc(b1,c0)
def s_b1(f0,f1,ta,tb):
    espacio((78,0,-50),5); gi=globo(f0,f1,ta,-.9,.42); cb=cyl(mcab(1.3),.05,26.5,(0,-10-13.2,0),(PI/2,0,0),gi,10); g=satelite(gi,(0,-37.2,0),1.1); g.rotation_euler=(-PI/2,0,0)
    tubo(mat('#ffd23f',.5,0,1.6,o=.5),[(37.2*math.cos(a),37.2*math.sin(a),0) for a in np.linspace(0,2*PI,181)[:-1]],.045,None,4,True)
    camara(f0,f1,ta,tb,[(0,(6,-34,7),(0,-12,0),30),(.45,(4,-88,46),(0,-6,-2),32),(1,(-4,-96,56),(0,-4,-2),32)],wi=(0,60),wo=(60,0),mano=.05)
@esc(c0,c1)
def s_c0(f0,f1,ta,tb):
    espacio((62,0,-35)); tierra(60,(0,120,-75),(.2,0,1.5)); g=satelite(); tir=lambda t:abs(math.sin((t-ta)*7.5)); mover(g,f0,f1,lambda t:(.05*math.sin(t*50),.0,-.55*tir(t)*ease((t-ta)/.5)-.9*ease((t-ta-.9)/.5)),lambda t:(.12*math.sin(t*23),.16*math.sin(t*19),.35))
    cb=E(); cablever((0,0,-1.3),(0,20,-90),.075,paso=.9,par=cb,m=mcab(.25)); mover(cb,f0,f1,lambda t:(.05*math.sin(t*50),0,-.55*tir(t)*ease((t-ta)/.5)-.9*ease((t-ta-.9)/.5)))
    chispas(f0,f1,ta+.35,(0,0,-1.2),24,3.5,mat('#ffc060',.5,0,12),.03,1,g=0,dur=.8); chispas(f0,f1,ta+.9,(0,0,-1.3),24,3.5,mat('#ffc060',.5,0,12),.03,7,g=0,dur=.8)
    camara(f0,f1,ta,tb,[(0,(5.5,-9.5,-2.5),(0,0,.0),30),(1,(4.5,-9.0,-3.0),(0,0,-.9),30)],wi=(-60,0),wo=(0,-60),shake=lambda t:.5)
@esc(c1,d0)
def s_c1(f0,f1,ta,tb):
    espacio((60,0,-70),5); tierra(60,(0,150,-62),(.5,.2,2.6)); d=tb-ta; P0=V((4,8,20)); P1=V((-3,86,-16)); pos=lambda t:P0.lerp(P1,cl((t-ta)/d)**1.7); g=E(); s=satelite(g); mover(g,f0,f1,pos,lambda t:(t*3.1,t*2.3,t*1.1))
    fu=[mat('#ff7a1e',.5,0,10),mat('#ffc24a',.5,0,14),mat('#ffe9b0',.5,0,16)]; dr=(P0-P1).normalized(); R=random.Random(2)
    for i in range(70):
        ph=R.random(); o=sph(fu[i%3],1,(0,0,0),None,10); off=V((R.gauss(0,.35),R.gauss(0,.35),R.gauss(0,.35)))
        def p(t,ph=ph,off=off): u=(t*2.3+ph)%1; return pos(t)+dr*(u*9+.4)+off*(1+u)
        def e(t,ph=ph): u=(t*2.3+ph)%1; return .0001 if t<ta+.45 else (1-u)*.42*ease((t-ta-.45)/.4)
        mover(o,f0,f1,p,None,e)
    fr=list(range(f0,f1+1)); 
    for i in range(18):
        o=cyl(mcab(.3),.06,1,seg=8); A=lambda t,i=i: pos(t)+(V((-4,118,-58))-pos(t))*(i/18)+V((math.sin(i*.9+t*9)*.8*min(1,i/3),0,math.cos(i*.7+t*7)*.6*min(1,i/3))); B=lambda t,i=i:A(t,i+1)
        mover(o,f0,f1,lambda t,A=A,B=B:(A(t)+B(t))/2,lambda t,A=A,B=B:(B(t)-A(t)).to_track_quat('Z','Y').to_euler(),lambda t,A=A,B=B:(1,1,(B(t)-A(t)).length))
    camara(f0,f1,ta,tb,[(0,(0,-9,16),(2.5,20,13),32),(1,(0,-5,10),(-1,60,-4),30)],wi=(0,60),wo=(0,60),shake=lambda t:.35)
@esc(d0,d1)
def s_d0(f0,f1,ta,tb):
    espacio((75,0,-60),5); gi=globo(f0,f1,ta,-.15,.1); gi.location=(0,0,0); cyl(mcab(1.4),.03,420,(0,-10-210,0),(PI/2,0,0),gi,10); g=satelite(gi,(0,-38,0),1.3); g.rotation_euler=(-PI/2,0,0)
    camara(f0,f1,ta,tb,[(0,(6,-30,4.5),(0,-10,0),30),(.3,(7,-54,6),(0,-36,0),30),(1,(13,-150,16),(.5,-60,0),30)],wi=(0,-60),wo=(70,0),mano=.05)
def asteroide(par=None,r=1,sd=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1); o=bpy.context.object; R=V((sd*3.1,0,0)); cr=[]; q=random.Random(sd)
    for _ in range(26): v=V((q.gauss(0,1),q.gauss(0,1),q.gauss(0,1))).normalized(); cr.append((v,q.uniform(.1,.34)))
    for v in o.data.vertices:
        n=v.co.normalized(); k=1+.34*noise.noise(n*1.1+R)+.14*noise.noise(n*2.7+R)+.05*noise.noise(n*7+R)+.018*noise.noise(n*22+R)
        for p,s in cr:
            d=(n-p).length/s
            if d<1.25: k-= .55*s*(1-d*d) if d<.9 else -.1*s*(1-abs(d-1.05)/.2)
        v.co=n*k*V((1.25,.95,.9)).length/1.8
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.materials.append(mat('#7d746a',.95,var=.35,bump=.9,sc_=3)); o.scale=(r,r,r); o.parent=par; return o
@esc(d1,e0)
def s_d1(f0,f1,ta,tb):
    espacio((58,0,-48),5.5); tierra(3.2,(9,70,-22),(.3,0,1.2)); g=E(); a=asteroide(g,4.2,3); mover(g,f0,f1,lambda t:(0,0,.12*math.sin(t*1.3)),lambda t:(.08*math.sin(t*.7),.05,.25+.1*(t-ta)))
    m=mat('#dfe4ea',.45,.3,.12); k=ease((.0+1)); R_=lambda a,b:(4.75*math.cos(a)*1.0,4.1*math.sin(a),b)
    cb=E(g); tubo(m,[(3.95*math.cos(a),-.1,3.75*math.sin(a)) for a in np.linspace(0,2*PI,90)[:-1]],.13,cb,8,True); tubo(m,[(-.1+.25*math.sin(a*2),-3.75*math.cos(a),3.7*math.sin(a)) for a in np.linspace(0,2*PI,90)[:-1]],.13,cb,8,True)
    lz=E(g,(0,-3.95,0)); 
    for s in(-1,1): tubo(m,[(s*(1.15*math.sin(a)**1.0+.0),-.12-.1*math.sin(a),.72*math.sin(a*2)*.8+.35*math.sin(a)) for a in np.linspace(0,PI,26)],.14,lz,8); tubo(m,[(0,-.1,0),(s*.3,-.25,-.5),(s*.75,-.3,-1.25),(s*.95,-.15,-1.9)],.13,lz,8)
    sph(m,.3,(0,-.15,0),lz,20); mover(lz,f0,f1,None,None,lambda t:lerp(.2,1,outb((t-ta-.35)/.35)))
    tubo(m,[(0,-3.9,-.3),(1.2,-2,-4.5),(4,20,-9),(9,64,-21)],.11,None,8)
    R=random.Random(5); [asteroide(None,R.uniform(.05,.25),i+9).__setattr__('location',(R.uniform(-9,9),R.uniform(-4,12),R.uniform(-7,8))) for i in range(7)]
    camara(f0,f1,ta,tb,[(0,(-5,-17,3),(0,0,.2),30),(1,(2.5,-15,1.2),(.2,0,-.3),30)],wi=(-70,0),wo=(70,0),mano=.1,shake=lambda t:.6*math.exp(-8*(t-ta-.5)) if t>ta+.5 else 0)
@esc(e0,e1)
def s_e0(f0,f1,ta,tb):
    espacio((75,0,-50),5); gi=globo(f0,f1,ta,-1.5,1.5); m=mcab(1.6); fr=list(range(f0,f1+1)); n=14
    for i in range(n):
        o=cyl(m,.09,1,par=gi,seg=8); fl=lambda t:1-ease((t-ta-.15)/.55); P=lambda t,i,fl=fl: V((6.5*math.sin(i/n*PI)*fl(t)*math.sin(i*.6+t*5),-10-44*i/n,3.5*math.sin(i/n*PI)*fl(t)*math.cos(i*.8+t*4)))
        mover(o,f0,f1,lambda t,i=i:(P(t,i)+P(t,i+1))/2,lambda t,i=i:(P(t,i+1)-P(t,i)).to_track_quat('Z','Y').to_euler(),lambda t,i=i:(1,1,(P(t,i+1)-P(t,i)).length*1.03))
    a=asteroide(gi,3.4,3); a.location=(0,-56.5,0); g=satelite(gi,(0,-34,0),1.1); g.rotation_euler=(-PI/2,0,0)
    camara(f0,f1,ta,tb,[(0,(10,-118,70),(0,-4,-3),33),(1,(0,-112,62),(0,-4,-3),33)],wi=(-70,0),wo=(0,60),mano=.05)
@esc(e1,f0)
def s_e1(f0,f1,ta,tb):
    dia(11); cesped(); [arbol((x,y,0),h,sd=i) for i,(x,y,h) in enumerate([(-9,18,6),(8,20,7),(-2,26,8),(16,26,8),(-17,26,8)])]; W=7.2; ph=lambda t:1.2+W*(t-ta)
    h=Persona(HE); an=E(None); mk=mat('#c9ccd0',.3,.8)
    h.bake(f0,f1,lambda t:dict(a='m_idle_neutral_01',f=12,loc=(0,0,0),rz=ph(t),key={**SO,'AK_25_JawOpen':.35},ik={s:tuple(V((math.sin(ph(t)),-math.cos(ph(t)),0))*.52+V((math.cos(ph(t))*(.05 if s=='L' else -.05),math.sin(ph(t))*(.05 if s=='L' else -.05),1.22))) for s in 'LR'},puno={'L':1.1,'R':1.1}))
    dv=lambda t:V((math.sin(ph(t)),-math.cos(ph(t)),0)); mano=E(); mover(mano,f0,f1,lambda t:dv(t)*.55+V((0,0,1.28))); 
    cu=E(); z1=1.28; lathe(mat('#d8402e',.45,bump=.1),[(0,-.18),(.13,-.18),(.18,.16),(.19,.16),(.19,.18),(.17,.18),(.125,-.165),(0,-.165)],par=cu); cyl(mat('#7fc4e8',.05),.165,.01,(0,0,.11),par=cu); tubo(mk,[(.18*math.cos(a),0,.17+.2*math.sin(a)) for a in np.linspace(0,PI,14)],.008,cu)
    mover(cu,f0,f1,lambda t:dv(t)*2.15+V((0,0,1.22)),lambda t:(0,0,ph(t)) if False else (V(dv(t))*-1).to_track_quat('Z','Y').to_euler()); ro=E(); cyl(mat('#c8a165',.9),.016,1.25,(0,0,.0),par=ro,seg=10); mover(ro,f0,f1,lambda t:dv(t)*1.17+V((0,0,1.25)),lambda t:dv(t).to_track_quat('Z','Y').to_euler())
    q=ganso((1.7,-.9,0),.3); posg(q,f0,f1,lambda t:(lambda k:dict(rz=.5,loc=(1.15,-1.05,-.03*k),cu=.1+1.0*k,pico=.5*k,cy=.0))(cl(1-abs(((ph(t)-1.05+PI)%(2*PI))-PI-.1)/1.1)**.6))
    camara(f0,f1,ta,tb,[(0,(.9,-5.6,1.0),(.25,0,1.3),27),(1,(.4,-5.1,.95),(.25,0,1.3),27)],wi=(0,-60),wo=(-60,0))
# ================= F: cable de acero =================
@esc(f0,f1)
def s_f0(f0_,f1_,ta,tb):
    dia(6); cablever((0,0,-8),(0,0,8),.55,7,1.6); ac=mat('#a8adb4',.3,.9); R=random.Random(4)
    for i in range(9):
        t0=ta+.12+i*.085; a=R.uniform(-2.6,-.5); z=R.uniform(-1.0,1.0); g=E(None,(.5*math.cos(a),.5*math.sin(a),z),(0,0,a)); k=R.choice([-1,1]); tubo(ac,[(.02+.55*u+.16*math.sin(u*9),.16*math.cos(u*9)-.16,k*(.1+.75*u-.5*u*u)) for u in np.linspace(0,1.15,26)],.045,g); mover(g,f0_,f1_,None,lambda t,t0=t0,a=a:(0,.25*math.sin((t-t0)*45)*math.exp(-6*max(0,t-t0)),a),lambda t,t0=t0:lerp(.001,1,outb((t-t0)/.1)) if t>t0 else .0001); chispas(f0_,f1_,t0,(.55*math.cos(a),.55*math.sin(a),z),12,3.4,mat('#ffc060',.5,0,14),.022,i,dur=.6)
    camara(f0_,f1_,ta,tb,[(0,(2.6,-5.2,-1.6),(0,0,.1),30),(1,(1.4,-4.3,-1.0),(0,0,.1),30)],wi=(-60,0),wo=(0,55),shake=lambda t:1.2)
@esc(f1,g0)
def s_f1(f0_,f1_,ta,tb):
    dia(6); cesped(); [arbol((x,y,0),h,sd=i) for i,(x,y,h) in enumerate([(-8,17,7),(7,19,7),(-1,25,8)])]; box(mat('#a39e94',.9,bump=.4),1.8,1.8,.5,(.9,1.0,.25)); ts=ta+.05; m=mat('#8d939b',.35,.9); n=30; L0=13.; R=random.Random(1)
    def P(i,t):
        u=max(0,t-ts); z0=.5+L0*i/n; k=i/n; z=z0-.5*44*u*u*(.3+.7*k); pi=V((.9+1.5*math.sin(u*9+k*5)*k*min(1,u*3),1.0-.8*k*min(1,u*2.5),z)); fl=V((.3+(.7+.9*k)*math.cos(i*.75),-.2+(.6+.7*k)*math.sin(i*.75),.07+.05*(i%4))); 
        return pi if z>fl.z else V((lerp(pi.x,fl.x,.8),lerp(pi.y,fl.y,.8),fl.z))
    for i in range(n):
        o=cyl(m,.085,1,seg=10); mover(o,f0_,f1_,lambda t,i=i:(P(i,t)+P(i+1,t))/2,lambda t,i=i:(P(i+1,t)-P(i,t)).to_track_quat('Z','Y').to_euler(),lambda t,i=i:(1,1,(P(i+1,t)-P(i,t)).length*1.06))
    up=cablever((0,0,0),(0,0,40),.085); mover(up,f0_,f1_,lambda t:(.9,1.0,13.5+60*max(0,t-ts)**2)); chispas(f0_,f1_,ts,(.9,1,6.5),40,6,mat('#ffc060',.5,0,14),.05,3,dur=1)
    for k in range(4): nubepolvo(f0_,f1_,ts+.25+k*.13,(R.uniform(-.6,1.5),R.uniform(-.6,.8),.05),.9,7,c='#8d7f58',sd=k,dur=.9)
    h=Persona(HE); h.bake(f0_,f1_,lambda t:(lambda k:dict(a='m_gestic_listen_nervous_01',f=20+(t-ta)*40,loc=(-.75-.5*k,-.7,-.0),rz=.5*(1-k)-.3*k,key=sus(),ov={'Spine1':(0,0,-.35*k),'Head':(0,0,.3*(1-k))},ik={'R':((-.93-.5*k,-.86,1.3+.42*k),k),'L':((-.6-.5*k,-.86,1.3+.42*k),k)},pole={'R':(-1,-.3,0),'L':(1,-.3,0)}))(ease((t-ts-.12)/.18)))
    q=ganso((.5,-1.0,0)); posg(q,f0_,f1_,lambda t:dict(loc=(.45+1.9*max(0,t-ts-.3),-1.5,.0),rz=1.2,an=t*22,cu=.5,pico=.6))
    camara(f0_,f1_,ta,tb,[(0,(-.2,-6.6,1.3),(.2,.3,4.2),25),(.5,(0,-6.0,1.2),(.1,0,1.6),26),(1,(.1,-5.7,1.15),(.0,0,1.3),26)],wi=(0,-50),wo=(60,0),shake=lambda t:1.3*math.exp(-3*max(0,t-ts-.45)) if t>ts+.4 else .15)
# ================= G: carbono =================
def mcarbono(s=3): return mtex('Carbon.png',s,.32,.0,tint='#8a8f98')
def nave(col='#dfe3e6',piso='#8f959b'):
    plano(mat(piso,.35,var=.08),60,60); box(mat(col,.8),60,.3,14,(0,11,7),bev=0); [box(mat('#b9c0c6',.5,.3),.35,.35,14,(x,10.7,7)) for x in range(-15,16,5)]; [box(mat('#ffffff',.5,0,7),5,.5,.1,(x,y,8.5),bev=0) for x in(-4,4) for y in(-3,1,5,9)]; area((-4,-6,9),(0,0,1.5),900,5); area((6,-2,7),(0,0,1.5),500,4,'#dbe9ff'); cielo('dia',fuerza=.55)
@esc(g0,g1)
def s_g0(f0_,f1_,ta,tb):
    nave(); C=V((0,0,1.9)); nr=mat('#17191c',.35,.2); ac=mat('#aeb4ba',.3,.85,bump=.1); na=mat('#f07a1a',.4)
    lathe(ac,[(1.35,-.18),(2.25,-.18),(2.3,0),(2.25,.12),(1.35,.12),(1.3,0),(1.35,-.18)],C,(PI/2,0,0),seg=72); lathe(mat('#2a2e33',.5,.5),[(1.5,.125),(2.1,.125),(2.1,.14),(1.5,.14)],C+V((0,-.0,0)),(PI/2,0,0),seg=72); [box(ac,.2,.5,1.9,(x,.1,.95)) for x in(-1.9,1.9)]; box(ac,4.6,1.1,.2,(0,.1,.1))
    rb=E(); cn=mcarbono(5); box(cn,.62,14,.03,(0,-7.6,1.9),par=rb,bev=0); mover(rb,f0_,f1_,lambda t:(0,-.9*(t-ta),0)); fr=range(f0_,f1_+1); pf=C+V((0,-1.15,0))
    for i in range(24):
        sg=1 if i%2 else -1; rr=1.95 if i%2 else 1.62; A=lambda t,i=i,sg=sg: 2*PI*i/24+sg*2.2*(t-ta); pos=lambda t,A=A,rr=rr: C+V((math.cos(A(t))*(rr+.1*math.sin(A(t)*12)),-.16,math.sin(A(t))*(rr+.1*math.sin(A(t)*12))))
        b=E(); cyl(na if i%3 else mat('#f5f6f7',.4),.085,.34,(0,-.17,0),(PI/2,0,0),b,18,bev=.01); cyl(nr,.07,.2,(0,-.2,0),(PI/2,0,0),b,18); mover(b,f0_,f1_,pos)
        h=cyl(nr,.012,1,seg=6); q=lambda t,i=i: pf+V((.29*math.cos(2*PI*i/24*1.0+ (1 if i%2 else -1)*2.2*(t-ta)),0,0)); p2=lambda t,pos=pos: pos(t)+V((0,-.34,0)); mover(h,f0_,f1_,lambda t,p2=p2,q=q:(p2(t)+q(t))/2,lambda t,p2=p2,q=q:(q(t)-p2(t)).to_track_quat('Z','Y').to_euler(),lambda t,p2=p2,q=q:(1,1,(q(t)-p2(t)).length))
    h=Persona('Medical_Female_02'); h.bake(f0_,f1_,lambda t:dict(a='f_idle_look_around_01',f=10+t*25,loc=(-2.9,.6,0),rz=.9)); cyl(ac,.16,1.3,(0,-3.2,1.72),(0,PI/2,0)); 
    camara(f0_,f1_,ta,tb,[(0,(1.9,-6.2,2.9),(0,-.5,1.9),30),(1,(.5,-4.9,2.5),(0,-.5,1.92),30)],wi=(-60,0),wo=(60,0))
def lab():
    plano(mat('#c9ced2',.25,var=.05),14,14); w=mat('#dfe6e8',.8); box(w,14,.2,3.4,(0,3.2,1.7),bev=0); box(w,.2,12,3.4,(-4,0,1.7),bev=0); box(w,.2,12,3.4,(4.2,0,1.7),bev=0); box(mat('#eef1f2',.9),14,14,.1,(0,0,3.4),bev=0); R=random.Random(8)
    [box(mat('#ffffff',.5,0,6),1.5,.5,.04,(x,y,3.33),bev=0) for x in(-2,1.2) for y in(-1.5,1.2)]; area((.2,-1.5,3.2),(0,0,1),170,3); area((-2.5,-3.5,2.6),(0,0,1.2),110,2,'#e4f0ff')
    te=mat('#2f6f78',.45); bl=mat('#f3f5f6',.35)
    box(te,7.6,.7,.86,(0,2.75,.43)); box(bl,7.7,.75,.05,(0,2.72,.89)); [box(mat('#c3cace',.4,.6),.18,.02,.02,(x,2.38,.7)) for x in np.arange(-3.4,3.6,.75)]
    for z in(1.55,2.05): box(mat('#aeb9bd',.5),6.6,.3,.03,(0,3.0,z))
    cs=['#2d7fb8','#d9532c','#e8b23a','#4f9e57','#8a4fa8','#e9eef0']
    for z in(.915,1.565,2.065):
        for i in range(26):
            x=-3.2+i*.25+R.uniform(-.06,.06)
            if R.random()<.28: continue
            r=R.uniform(.035,.07); h=R.uniform(.12,.3); m=mat(R.choice(cs),.15,coat=.5); lathe(m,[(0,0),(r,0),(r,h*.6),(r*.45,h*.8),(r*.45,h),(0,h)],(x,2.95 if z>1 else 2.8,z),seg=18)
    box(mat('#1d2328',.3),.9,.05,.55,(2.4,2.9,1.3)); box(mat('#4fb7e8',.4,0,2.2),.84,.01,.49,(2.4,2.87,1.3),bev=0); cielo('dia',fuerza=.5)
@esc(g1,g2)
def s_g1(f0_,f1_,ta,tb):
    lab(); g=E(); box(mcarbono(9),.34,.004,6,(0,0,1.8),par=g,bev=0); mover(g,f0_,f1_,lambda t:(.1,-.55,0),lambda t:(0,0,.15+PI*.5*ease((t-ta-.08)/.5)+.06*math.sin(t*9)))
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=20+t*20,loc=(-.55,-.1,0),rz=.45,key=sus(.6),ov={'Head':(0,0,0),'Spine1':(0,0,-.12)},ik={'R':(-.28,-.62,1.18)}))
    q=ganso((.75,-.2,0)); posg(q,f0_,f1_,lambda t:dict(rz=-.9,cu=-.1+.1*math.sin(t*9)))
    camara(f0_,f1_,ta,tb,[(0,(.2,-3.1,1.45),(-.08,0,1.3),30),(1,(.0,-2.75,1.45),(-.08,0,1.32),30)],wi=(-60,0),wo=(0,60))
def bus(par=None):
    g=E(par); am=mat('#f5b301',.35,coat=.6); ne=mat('#16181b',.5); vi=mat('#16242f',.08,.2); ac=mat('#c9ced3',.25,.9); box(am,2.4,7.2,2.35,(0,.6,1.75),par=g,bev=.16); box(am,2.1,1.5,1.25,(0,-3.6,1.2),par=g,bev=.15); box(ne,2.5,8.9,.12,(0,-.1,.55),par=g)
    for s in(-1,1):
        for i in range(7): box(vi,.04,.82,.75,(s*1.2,-2.3+i*.97,2.25),par=g,bev=.03)
        for z in(1.05,1.45,1.78): box(ne,.03,7.0,.06,(s*1.205,.6,z),par=g,bev=0)
        for y in(-3.4,2.6): cyl(ne,.5,.32,(s*1.05,y,.5),(0,PI/2,0),g,32,bev=.06); cyl(ac,.24,.34,(s*1.06,y,.5),(0,PI/2,0),g,24)
        cyl(mat('#fff6d8',.3,0,1.5),.14,.08,(s*.75,-4.37,1.25),(PI/2,0,0),g,20); cyl(mat('#e0301e',.3,0,2),.1,.06,(s*.85,-2.99,2.75),(PI/2,0,0),g,16); cyl(mat('#e0301e',.3,0,1.5),.13,.06,(s*.9,4.22,1.2),(PI/2,0,0),g,16)
    box(vi,2.0,.05,.95,(0,-3.02,2.15),par=g,bev=.05); box(ac,2.3,.15,.22,(0,-4.45,.68),par=g); box(mat('#f5b301',.35),1.7,.1,.3,(0,-3.0,2.78),par=g); texto('SCHOOL BUS',ne,.24,(0,-3.06,2.78),par=g); texto('SCHOOL BUS',ne,.34,(-1.23,.6,2.75),(PI/2,0,-PI/2),par=g); texto('SCHOOL BUS',ne,.34,(1.23,.6,2.75),(PI/2,0,PI/2),par=g); [box(ne,.9,.03,.05,(0,-4.36,.95+k*.13),par=g) for k in range(5)]; return g
@esc(g2,h0)
def s_g2(f0_,f1_,ta,tb):
    dia(9); cesped(); [arbol((x,y,0),h,sd=i) for i,(x,y,h) in enumerate([(-9,20,7),(9,22,7),(1,28,8)])]; pv=E(None,(.3,.8,26)); sw=lambda t:.055*math.sin((t-ta)*3.2); mover(pv,f0_,f1_,None,lambda t:(0,sw(t),.3*math.sin((t-ta)*1.4)+.5)); B=bus(pv); B.location=(0,1.75,-20.7); B.rotation_euler=(PI/2,0,0)
    box(mcarbono(5),.42,.02,18,(0,0,-7.5),par=pv,bev=0); box(mat('#c9ced3',.25,.9),.7,.35,.25,(0,0,-16.4),par=pv)
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_cheer_03',f=20+(t-ta)*34,loc=(-1.25,-1.9,0),rz=.1,key=SO)); q=ganso((1.2,-2.1,0)); posg(q,f0_,f1_,lambda t:dict(rz=.4,cu=-.35+.15*math.sin(t*9),pico=.4))
    camara(f0_,f1_,ta,tb,[(0,(-1.8,-11.6,1.0),(.1,0,3.7),25),(1,(-.5,-10.4,1.1),(.2,0,3.7),25)],wi=(0,-55),wo=(-70,0))
# ================= H: huracán =================
def lluvia(f0_,f1_,n=260,dx=9,vz=16,c=(0,0,3),ex=(7,7,7),sd=1,r=.006,L_=.5):
    m=mat('#cfdbe6',.2,0,.35,o=.55); R=random.Random(sd); a=math.atan2(dx,vz)
    for g_ in range(10):
        vs=[];fs=[]
        for i in range(n//10):
            p=V((R.uniform(-ex[0],ex[0]),R.uniform(-ex[1],ex[1]),R.uniform(-ex[2],ex[2]))); d=V((math.sin(a),0,-math.cos(a)))*L_*R.uniform(.6,1.3); k=len(vs); s=V((r,0,0)); vs+=[p-s,p+s,p+d+s,p+d-s]; fs.append((k,k+1,k+2,k+3))
        o=mesh(vs,fs,m,None); ph=R.random(); T_=ex[2]*2/vz
        mover(o,f0_,f1_,lambda t,ph=ph:V(c)+V((dx,0,-vz))*(((t/T_+ph)%1)-.5)*T_)
@esc(h0,h1)
def s_h0(f0_,f1_,ta,tb):
    cielo('tormenta',sem=2,fuerza=1.35); sol((50,0,-40),2.6,'#dfe8f4',4); oceano(90,3.0,1.2,12,2,f0_,f1_,c='#24444c',sem=3,loc=(0,56,-1.9),espuma=.3,vel=1.8); box(mat('#8f8c86',.32,bump=.35,var=.12),40,9,2.2,(0,2.5,-1.1)); [palma((x,y,0),h,sd=i,viento=.75) for i,(x,y,h) in enumerate([(-3.4,4.2,6.5),(3.6,5,7.5),(-6,6,7)])]
    box(mat('#9a958c',.9,bump=.5),2.0,2.0,1.1,(1.5,5.2,.55)); cb=E(None,(1.5,5.2,1.1)); tubo(mat('#22252a',.5,.3),[(0,0,z) if z<1 else (.0,0,z) for z in range(0,60,2)],.09,cb); mover(cb,f0_,f1_,None,lambda t:(.03*math.sin(t*19),.10+.05*math.sin(t*13),0))
    gr=mat('#4a5158',.45,.7); cyl(gr,.06,4.4,(-.85,.1,2.2)); box(gr,.9,.1,.08,(-.5,.1,4.35)); box(mat('#ffe9b0',.4,0,5),.5,.16,.06,(-.25,.1,4.28))
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_run_fast_01',f=t*16,rot=(0,-PI/2+.10+.13*math.sin(t*11),.05),loc=(.98,-.02,1.62+.10*math.sin(t*11)),key=sus(1.1),ik={'R':(-.80,-.08,1.68),'L':(-.80,-.06,1.92)},pole={'R':(0,-1,-.4),'L':(0,-1,.4)},puno={'L':1.3,'R':1.3},ov={'Head':(0,0,-.3)}))
    ts=ta+.55; q=ganso((0,0,0)); mover(q.g,f0_,f1_,lambda t:(-4+9.5*(t-ts),-1.0,1.3+1.1*(t-ts)+.25*math.sin(t*9)),lambda t:(t*3,t*9,t*2)); 
    R=random.Random(4)
    for i in range(16): o=mesh([(-.1,-.05,0),(.1,-.05,0),(.1,.05,.03),(-.1,.05,0)],[(0,1,2,3)],mat('#4f7d32',.7)); ph=R.random()*3; y=R.uniform(-2.5,3); z=R.uniform(.3,4); mover(o,f0_,f1_,lambda t,ph=ph,y=y,z=z:(((t*9+ph*4)%12)-6,y,z+.4*math.sin(t*7+ph)),lambda t,ph=ph:(t*9+ph,t*12,ph))
    lluvia(f0_,f1_,420,13,13,(0,0,3))
    camara(f0_,f1_,ta,tb,[(0,(-.4,-5.9,1.7),(.2,0,2.0),27),(1,(.1,-5.0,1.65),(.2,0,2.0),27)],wi=(70,0),wo=(-70,0),shake=lambda t:.7)
def plataforma(par=None,luz=0,esc=1):
    """Earth Port: disco flotante r=20, torre central para el cable"""
    g=E(par); g.scale=(esc,)*3; bl=mat('#eceef0',.4,.1,bump=.1); gr=mat('#8b9299',.6,.3,bump=.2); ro=mat('#d8462c',.45); cu=mat('#5f666d',.8,var=.1,sc_=.6); az=mventanas('#dfe4e8','#21405c',1.1,1.0,luz=luz)
    lathe(ro,[(0,-3),(17,-3),(19.6,-1.0),(19.8,.4),(0,.4)],par=g,seg=72); lathe(bl,[(19.9,.4),(20.4,.5),(20.4,1.9),(19.9,2),(0,2)],par=g,seg=72); lathe(cu,[(0,2.02),(19.4,2.02)],par=g,seg=72,smooth=False)
    for r,w in((18.2,.25),(13.2,.2)): tubo(mat('#f4d23a',.6,0,luz*.4),[(r*math.cos(a),r*math.sin(a),2.03) for a in np.linspace(0,2*PI,97)[:-1]],w*.3,g,4,True)
    lathe(bl,[(0,2),(6.4,2),(6.1,4.2),(4.4,6.2),(3.0,10),(2.3,15),(2.5,15.6),(2.5,16.2),(0,16.2)],par=g,seg=48); lathe(az,[(6.42,2.6),(6.25,3.9)],par=g,seg=48)
    for i in range(6): a=2*PI*i/6+.3; tubo(gr,[(8.5*math.cos(a),8.5*math.sin(a),2),(2.6*math.cos(a),2.6*math.sin(a),13.5)],.28,g)
    for i,(a,r,w,d,h) in enumerate([(.5,13,5,4,4.5),(1.5,13.5,6,3.4,3.2),(2.55,13,4.2,4.2,6),(3.7,13.6,6,3.6,3),(5.6,13,4,4,5)]): b=box(az,w,d,h,(r*math.cos(a),r*math.sin(a),2+h/2),(0,0,a+PI/2),g,bev=0); box(gr,w*.5,d*.5,.6,(r*math.cos(a),r*math.sin(a),2.3+h),(0,0,a+PI/2),g)
    x,y=13.5*math.cos(4.7),13.5*math.sin(4.7); cyl(mat('#3c4248',.8),3.4,.1,(x,y,2.08),par=g,seg=48); tubo(mat('#f2f4f5',.6),[(x+2.9*math.cos(a),y+2.9*math.sin(a),2.14) for a in np.linspace(0,2*PI,49)[:-1]],.08,g,4,True); [box(mat('#f2f4f5',.6),*s_,(x+ox,y,2.15),par=g,bev=0) for s_,ox in(((.35,2.4,.03),-.7),((.35,2.4,.03),.7),((1.2,.35,.03),0))]
    for a in(.05,3.1): cx,cy=17*math.cos(a),17*math.sin(a); cyl(ro,.3,8,(cx,cy,6),par=g); tubo(ro,[(cx,cy,10),(cx*.55,cy*.55+4,11.5)],.22,g); cyl(gr,.04,5,(cx*.55,cy*.55+4,9),par=g)
    if luz:
        for i in range(24): a=2*PI*i/24; sph(mat('#ffd890' if i%2 else '#ff5a3a',.5,0,30),.22,(20*math.cos(a),20*math.sin(a),2.3),g,10)
        punto((0,-9,9),9000,2,'#ffd9a0',g); punto((8,-12,8),5000,2,'#9fd0ff',g); punto((-9,-11,7),6000,2,'#ffb070',g)
    return g
def salpica(f0_,f1_,t0,c_,r,n=60,sd=3,v=14):
    R=random.Random(sd); m=mat('#eaf4f8',.4)
    for i in range(n):
        a=R.uniform(0,2*PI); vr=R.uniform(.25,1)*v*.55; vz=R.uniform(.5,1.1)*v; s=R.uniform(.1,.35); o=sph(m,s,par=None,seg=10); mover(o,f0_,f1_,lambda t,a=a,vr=vr,vz=vz:(lambda u:(c_[0]+math.cos(a)*(r+vr*u),c_[1]+math.sin(a)*(r+vr*u),c_[2]+vz*u-9*u*u))(max(0,t-t0)),None,lambda t:(1,1,1.6) if 0<t-t0<1.6 else .0001)
    nubepolvo(f0_,f1_,t0,(c_[0],c_[1],c_[2]-3),r*1.0,16,c='#eef5f8',sd=sd,dur=1.1,sube=.12)
@esc(h1,h2)
def s_h1(f0_,f1_,ta,tb):
    cielo('dia',sem=14); sol((52,0,-40),4.2); oceano(160,1.3,1.1,13,3,f0_,f1_,c='#0d4a66',loc=(0,90,0),vel=1.5); ti=ta+.3; z=lambda t: 26*(ti-t)/.3+1.2 if t<ti else 1.2-2.6*math.exp(-3.2*(t-ti))*math.cos((t-ti)*6.5)+.0; z2=lambda t: z(t) if t<ti else 1.2+(-3.0*math.sin(min(1,(t-ti)/.14)*PI/2)*math.exp(-2.4*(t-ti))*math.cos((t-ti)*6)); g=plataforma(); cable(g,16,500,.34,m=mat('#1f2226',.5,.2)); mover(g,f0_,f1_,lambda t:(0,0,z2(t)),lambda t:(.03*math.sin(t*3),.05*math.sin((t-ti)*4)*math.exp(-1.2*max(0,t-ti)),.5)); salpica(f0_,f1_,ti,(0,0,0),20,90)
    camara(f0_,f1_,ta,tb,[(0,(-22,-82,24),(0,0,10),30),(1,(-8,-74,16),(0,0,11),30)],wi=(70,0),wo=(0,-50),shake=lambda t:1.2*math.exp(-4*(t-ti)) if t>ti else 0)
def mhuracan():
    M,nt,b=_nt('hur'); L_=nt.links.new; tc=N(nt,'ShaderNodeTexCoord'); s=N(nt,'ShaderNodeSeparateXYZ'); L_(tc.outputs['Object'],s.inputs[0]); ln=N(nt,'ShaderNodeVectorMath',operation='LENGTH'); L_(tc.outputs['Object'],ln.inputs[0]); at=N(nt,'ShaderNodeMath',operation='ARCTAN2'); L_(s.outputs[1],at.inputs[0]); L_(s.outputs[0],at.inputs[1]); lg=N(nt,'ShaderNodeMath',operation='LOGARITHM'); L_(ln.outputs['Value'],lg.inputs[0]); lg.inputs[1].default_value=2.718; m1=N(nt,'ShaderNodeMath',operation='MULTIPLY'); m1.inputs[1].default_value=2.6; L_(lg.outputs[0],m1.inputs[0]); ad=N(nt,'ShaderNodeMath',operation='ADD'); L_(at.outputs[0],ad.inputs[0]); L_(m1.outputs[0],ad.inputs[1]); co=N(nt,'ShaderNodeMath',operation='COSINE'); si=N(nt,'ShaderNodeMath',operation='SINE'); L_(ad.outputs[0],co.inputs[0]); L_(ad.outputs[0],si.inputs[0]); cb=N(nt,'ShaderNodeCombineXYZ'); L_(co.outputs[0],cb.inputs[0]); L_(si.outputs[0],cb.inputs[1]); L_(ln.outputs['Value'],cb.inputs[2]); nz=N(nt,'ShaderNodeTexNoise',_Scale=1.5,_Detail=12,_Roughness=.66); L_(cb.outputs[0],nz.inputs['Vector'])
    rd=ramp(nt,ln.outputs['Value'],[(0,0.),(.05,0.),(.085,1.),(.3,.72),(.72,.52),(1,0.)]); mu=N(nt,'ShaderNodeMath',operation='ADD'); mu.inputs[1].default_value=-.5; L_(rd,mu.inputs[0]); a2=N(nt,'ShaderNodeMath',operation='ADD'); L_(mu.outputs[0],a2.inputs[0]); L_(nz.outputs[0],a2.inputs[1]); al=ramp(nt,a2.outputs[0],[(.48,0.),(.66,.75),(.8,1.)]); L_(al,b.inputs['Alpha']); b.inputs['Base Color'].default_value=(.86,.89,.92,1); b.inputs['Roughness'].default_value=1; bu=N(nt,'ShaderNodeBump',_Strength=.9,_Distance=.12); L_(a2.outputs[0],bu.inputs['Height']); L_(bu.outputs[0],b.inputs['Normal']); return M
@esc(h2,i0)
def s_h2(f0_,f1_,ta,tb):
    cielo('dia',sem=2); sol((48,0,-60),4.2); oceano(260,1.0,1.0,13,4,f0_,f1_,c='#0d4a66',vel=2,loc=(0,120,0)); hu=plano(mhuracan(),2,2,(-62,170,24)); hu.scale=(112,112,24); mover(hu,f0_,f1_,None,lambda t:(0,0,1.1*t)); x=lambda t:-30+44*max(0,t-ta)**1.2; g=plataforma(); cable(g,16,600,.34,m=mat('#1f2226',.5,.2)); mover(g,f0_,f1_,lambda t:(x(t),0,1.0+.3*math.sin(t*3)),lambda t:(0,-.05,.5)); es=E(); estela(es,110,18,44); mover(es,f0_,f1_,lambda t:(x(t),0,1.0))
    for i in range(46):
        k=(i+.5)/46*2-1; o=puff(None,(0,0,0),1,'#f2f8fa'); ph=(i*.618)%1; mover(o,f0_,f1_,lambda t,k=k:(x(t)+20.3*math.cos(k*1.5),20.3*math.sin(k*1.5),.9),None,lambda t,ph=ph:(2.3,2.3,1.8+1.0*math.sin(t*14+ph*9)))
    camara(f0_,f1_,ta,tb,[(0,(-22,-95,120),(-34,46,0),30),(1,(8,-86,104),(-14,44,0),30)],wi=(0,50),wo=(0,60),shake=lambda t:.1)
# ================= I: basura espacial =================
def capsula(par=None,gente=True,f0_=1,f1_=2,quien=None):
    """cabina escaladora: r=1.7, alto 5.4; ventana corrida z 1.55-3.35"""
    g=E(par); bl=mat('#f1f3f5',.32,.05,coat=.4); gr=mat('#5d656d',.45,.6); na=mat('#ef7d1a',.4); lathe(bl,[(0,-.25),(.7,-.2),(1.45,.35),(1.68,.9),(1.72,1.5)],par=g,seg=64); lathe(bl,[(1.72,3.4),(1.66,4.0),(1.3,4.7),(.6,5.1),(0,5.15)],par=g,seg=64); lathe(na,[(1.735,1.12),(1.745,1.15),(1.745,1.42),(1.735,1.45)],par=g,seg=64); [lathe(gr,[(1.66,z-.05),(1.76,z-.05),(1.76,z+.05),(1.66,z+.05)],par=g,seg=64) for z in(1.52,3.4)]
    for i in range(10): a=2*PI*i/10+.32; box(gr,.07,.07,1.85,(1.7*math.cos(a),1.7*math.sin(a),2.46),(0,0,a),g)
    lathe(mat('#cfe3ee',.02,0,o=.1,spec=.7),[(1.69,1.55),(1.69,3.37)],par=g,seg=64); cyl(mat('#a8774a',.5),1.6,.05,(0,0,1.5),par=g,seg=48); cyl(mat('#f4efe4',.8),1.6,.05,(0,0,3.42),par=g,seg=48); cyl(mat('#fff3dc',.5,0,9),.5,.03,(0,0,3.38),par=g); punto((0,-.9,3.15),260,.3,'#ffe8c4',g); cyl(mat('#d9dee2',.5),.22,1.9,(0,.0,2.45),par=g)
    for s in(-1,1): box(gr,.3,.6,1.0,(s*.34,0,5.5),par=g); cyl(mat('#22262a',.6),.2,.5,(s*.2,0,5.75),(PI/2,0,0),g,20); cyl(mat('#22262a',.6),.2,.5,(s*.2,0,5.3),(PI/2,0,0),g,20)
    for i in range(2): a=PI*i-.12; p=E(g,(1.3*math.cos(a),1.3*math.sin(a),4.5),(0,0,a)); q_=box(mpanel(),2.3,.04,1.3,(1.45,0,.0),(0,0,0),p,bev=0); box(mat('#dfe3e8',.35,.8),.5,.06,.06,(.1,0,0),par=p)
    return g
def junk(par=None,k=0,s=1):
    g=E(par); g.scale=(s,)*3; R=random.Random(k); ac=mat('#aab0b7',.3,.9,bump=.3); oro=mat('#d9a33a',.28,.9,bump=.9,sc_=9)
    if k%4==0: cyl(ac,.3,1.1,(0,0,0),par=g,seg=6); cyl(ac,.62,.4,(0,0,.7),par=g,seg=6); [tubo2(ac,.31,.03,(0,0,-.5+.09*i),g,(0,0,0)) for i in range(9)]
    elif k%4==1: box(mpanel(),1.8,.05,1.2,par=g,bev=0); box(ac,1.9,.03,.06,(0,0,.62),par=g); box(ac,1.0,.03,.06,(-.3,0,-.62),(0,.4,0),par=g)
    elif k%4==2: box(oro,.9,.7,1.0,par=g,bev=.05); box(ac,.5,.4,.9,(.3,0,.6),(0,.6,0),par=g); tubo(ac,[(0,0,.5),(.5,.2,1.2),(.3,.1,1.7)],.03,g)
    else: lathe(ac,[(0,-.7),(.45,-.7),(.5,-.2),(.5,.6),(.3,.9),(.28,.9),(.47,.6),(.47,-.2),(.4,-.66),(0,-.66)],par=g)
    return g
@esc(i0,i1)
def s_i0(f0_,f1_,ta,tb):
    espacio((58,0,-30),5); tierra(60,(0,110,-70),(.3,0,2.2)); g=capsula(); mover(g,f0_,f1_,lambda t:(0,0,1.6*(t-ta)),lambda t:(0,0,.3)); cable(None,-200,300,.05,m=mcab(.3)); camara(f0_,f1_,ta,tb,[(0,(-6,-15,2),(0,0,2.5),30),(1,(-4.5,-13,2.4),(0,0,3.2),30)],wi=(0,-60),wo=(-60,0))
@esc(i1,i2)
def s_i1(f0_,f1_,ta,tb):
    espacio((58,0,-30),5); area((2,-5,4),(0,0,0),900,3); area((-3,-4,-3),(0,0,0),260,3,'#9fc4ff'); e=tierra(60,(0,120,-66),(.3,0,2.6)); mover(e,f0_,f1_,lambda t:(-5*(t-ta),120,-66)); b=E(None,(0,0,0),(0,PI/2,0)); la=mat('#c98a3a',.22,.95); co=mat('#b0603a',.25,.95); lathe(co,[(.30,.55),(.295,.8),(.24,1.15),(.13,1.45),(0,1.6)],par=b); lathe(la,[(0,-.9),(.33,-.9),(.33,-.84),(.28,-.8),(.33,-.74),(.335,.3),(.31,.55),(.30,.56)],par=b); mover(b,f0_,f1_,lambda t:(.25*math.sin(t*2)-.3,0,.05*math.sin(t*5)),lambda t:(t*6,PI/2,0) if False else (0,PI/2,0))
    tp=[ta+.55,ta+.95,ta+1.15,ta+1.5,ta+1.75]
    for i,t0 in enumerate(tp): g=junk(None,i,[1.0,.9,.8,1.1,.9][i]); y,z=[(-1.2,.75),(1.5,-1.3),(-.9,-1.0),(-1.6,1.2),(1.8,.9)][i]; mover(g,f0_,f1_,lambda t,t0=t0,y=y,z=z:((t-t0)*26-2+.0,y,z+.3*(t-t0)),lambda t,i=i:(t*7+i,t*5,t*4))
    camara(f0_,f1_,ta,tb,[(0,(1.5,-6.6,.8),(0,0,.0),32),(1,(-.5,-6.8,.5),(.3,0,0),32)],wi=(-60,0),wo=(0,60),shake=lambda t:1.4*sum(math.exp(-10*abs(t-a)) for a in tp))
@esc(i2,i3)
def s_i2(f0_,f1_,ta,tb):
    cielo('dia',sem=5); sol((52,0,-40),4.2); oceano(160,1.6,1.1,13,3,f0_,f1_,c='#0d4a66',loc=(0,90,0),vel=2); x=lambda t:-16+34*ease((t-ta)/(tb-ta)); g=plataforma(); cb=E(g); tubo(mat('#1f2226',.5,.2),[(-.0012*z*z*.5,0,16+z) for z in range(0,200,8)],.34,cb); mover(g,f0_,f1_,lambda t:(x(t),0,1.2),lambda t:(0,-.09,.5)); es=E(); estela(es,90,18,38,z=1.2); mover(es,f0_,f1_,lambda t:(x(t),0,.6))
    for i in range(46):
        k=(i+.5)/46*2-1; o=puff(None,(0,0,0),1,'#f2f8fa'); ph=(i*.618)%1; mover(o,f0_,f1_,lambda t,k=k:(x(t)+20.3*math.cos(k*1.5),20.3*math.sin(k*1.5),1.0),None,lambda t,ph=ph:(2.3,2.3,2.2+1.3*math.sin(t*14+ph*9)))
    camara(f0_,f1_,ta,tb,[(0,(10,-70,10),(-4,0,10),28),(1,(18,-66,9),(8,0,10),28)],wi=(0,-50),wo=(0,60),shake=lambda t:.3)
@esc(i3,j0)
def s_i3(f0_,f1_,ta,tb):
    espacio((58,0,-30),5); tierra(60,(0,110,-70),(.3,0,2.2)); tp=ta+.72; bx=lambda t:-2.9*math.exp(-((t-tp)/.26)**2); g=capsula(); mover(g,f0_,f1_,lambda t:(bx(t),0,0),lambda t:(0,-.10*(bx(t+.03)-bx(t-.03))/.06*.25,.3)); m=mcab(.3); n=26; Z=lambda i:-26+i*2.2; X=lambda i,t: bx(t)*math.exp(-((Z(i)-2.5)/13)**2); 
    for i in range(n): o=cyl(m,.05,1,seg=8); mover(o,f0_,f1_,lambda t,i=i:((X(i,t)+X(i+1,t))/2,0,(Z(i)+Z(i+1))/2),lambda t,i=i:(0,math.atan2(X(i+1,t)-X(i,t),2.2),0),lambda t:(1,1,2.25))
    h=Persona(HE,par=g); h.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=10,loc=(-.3,-1.05,1.53),rz=-.25+.3*math.sin((t-ta)*3),key=sus(1.2),ik={'R':(-.62+0*bx(t),-1.55,2.95),'L':(.05,-1.55,2.95)} if False else {})); q=ganso((.55,-1.05,1.95),par=g); box(mat('#7a5230',.6),.6,.5,.42,(.55,-.95,1.73),par=g); posg(q,f0_,f1_,lambda t:dict(loc=(.55,-1.0,1.94),rz=-.2,pico=.7,cu=-.1,cy=.5*math.sin(t*12)))
    for i,(z,y,s,dt) in enumerate([(2.6,.0,1.6,0),(4.6,.6,1.1,.05),(1.0,-.7,1.0,-.04),(6.4,0,.9,.09),(-1.2,.5,1.0,.03)]): j=junk(None,i,s); mover(j,f0_,f1_,lambda t,z=z,y=y,dt=dt:(.6+(t-tp-dt)*9,y-(t-tp-dt)*24,z+(t-tp)*2),lambda t,i=i:(t*9+i,t*6,t*5))
    camara(f0_,f1_,ta,tb,[(0,(-2.5,-13.5,2.8),(-.4,0,2.7),30),(1,(-1.2,-11.5,2.7),(-.4,0,2.6),30)],wi=(0,-60),wo=(70,0),shake=lambda t:1.6*math.exp(-9*abs(t-tp-.05)))
# ================= J/K: dentro de la cabina =================
def salon(f0_,f1_,tier=True,ang=0,Rr=3.4):
    espacio((58,0,-20),4); 
    if tier: tierra(60,(0,88,-46),(.35,0,ang))
    pa=mat('#ece7dc',.7); na=mat('#ef7d1a',.45); gr=mat('#6a727a',.4,.6); seg=72; 
    def arco(m,pr,a0=-.15*PI,a1=1.15*PI,n=60):
        vs=[];fs=[]; k=len(pr)
        for i in range(n+1): a=a0+(a1-a0)*i/n; vs+=[(r*math.cos(a),r*math.sin(a),z) for r,z in pr]
        for i in range(n): fs+=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for j in range(k-1)]
        o=mesh(vs,fs,m,smooth=True); es=o.modifiers.new('e','EDGE_SPLIT'); es.split_angle=.6; return o
    arco(pa,[(Rr,0),(Rr,.85),(Rr+.05,.95)]); arco(na,[(Rr-.01,.66),(Rr-.03,.68),(Rr-.03,.78),(Rr-.01,.8)]); arco(pa,[(Rr+.05,2.35),(Rr,2.45),(Rr-.35,2.8),(Rr-.9,2.95)]); arco(mat('#fff0d6',.5,0,5),[(Rr-.36,2.79),(Rr-.5,2.84)])
    for a in np.linspace(-.1*PI,1.1*PI,10): box(gr,.09,.12,1.45,((Rr+.03)*math.cos(a),(Rr+.03)*math.sin(a),1.65),(0,0,a))
    plano(mtex('hardwood2_diffuse.jpg',.5,.4,bumpf='hardwood2_bump.jpg',bs=.1),12,12); cyl(mat('#3b5a86',.95,bump=.5,sc_=30),2.1,.02,(0,.3,.012),seg=64); plano(pa,12,12,(0,0,2.97)); cyl(mat('#fff3dc',.5,0,7),.55,.05,(0,.2,2.93)); area((0,-3.2,2.7),(0,.6,1.2),260,2.2,'#fff0dc'); punto((0,.4,2.6),110,.4,'#ffe9c8')
def banco(par,loc,rz=0,l=1.6,c='#2f6f78'): g=E(par,loc,(0,0,rz)); m=mat(c,.7,bump=.2); box(m,l,.55,.16,(0,0,.4),par=g,bev=.05); box(m,l,.14,.55,(0,.27,.68),(-.12,0,0),g,bev=.05); [box(mat('#9aa2a9',.3,.8),.06,.45,.34,(x,0,.17),par=g) for x in(-l/2+.15,l/2-.15)]; return g
def altavoz(loc,rz=0,s=1): g=E(None,loc,(0,0,rz)); g.scale=(s,)*3; box(mat('#26292d',.5),.5,.3,.7,par=g,bev=.03); [lathe(mat('#4a4f55',.5,.3),[(0,-.0),(r*.35,.0),(r*.9,-.05),(r,-.0),(r,.03)],(0,-.16,z),(PI/2,0,0),g) for r,z in((.19,-.12),(.09,.2))]; return g
@esc(j0,j1)
def s_j0(f0_,f1_,ta,tb):
    salon(f0_,f1_,ang=1.0); banco(None,(-1.7,1.9,0),.55,1.9); banco(None,(1.7,1.9,0),-.55,1.9); altavoz((0,3.1,2.55)); dt=(tb-ta)/7; D_=lambda t:int(cl((t-ta)/dt,0,6.99))
    PS=[(HE,(0,.35,0),0,['m_idle_neutral_01','m_idle_waiting_01','m_idle_look_around_01','m_idle_scratch_head_01','m_idle_yawn_01','m_idle_cough_01','m_gestic_listen_nervous_01'])]
    h=Persona(HE); A=PS[0][3]; h.bake(f0_,f1_,lambda t:(lambda d:dict(a=A[d],f=[20,60,40,70,110,40,90][d]+((t-ta)%dt)*30,loc=((-.25+.1*(d%3)),.1+.1*(d%2),0),rz=[.1,-.3,.4,-.1,.05,.5,0][d],key=serio(.3+d*.15),ov={'Spine1':(0,0,-.05*d)}))(D_(t)))
    for i,(n,x,y,r,a) in enumerate([('Business_Male_01',-1.25,.95,.5,'m_idle_waiting_01'),('Female_Adult_01',1.15,1.0,-.45,'f_idle_waiting_01'),('Male_Adult_13',-2.0,.2,.9,'m_idle_yawn_01'),('Female_Party_02',2.0,.35,-.9,'f_idle_yawn_01'),('Male_Adult_04',.75,2.0,-.2,'m_idle_look_around_03'),('Pilot_Male_01',-.6,2.1,.1,'m_idle_nervous_01')]):
        p=Persona(n); p.bake(f0_,f1_,lambda t,i=i,x=x,y=y,r=r,a=a:(lambda d:dict(a=a,f=(i*47+d*61)%250+((t-ta)%dt)*30,loc=(x+.15*math.sin(d*2.1+i),y+.1*math.cos(d*1.7+i),0),rz=r+.35*math.sin(d*1.9+i)))(D_(t)))
    q=ganso((0,0,0)); posg(q,f0_,f1_,lambda t:(lambda d:dict(loc=([.7,.5,.85,-.8,.6,.75,.6][d],[-.55,-.3,-.6,-.5,-.45,-.55,-.5][d],0),rz=[0,.6,-.9,1.2,.2,-.5,.1][d],cu=[0,.5,0,.9,-.3,.3,.9][d]))(D_(t)))
    camara(f0_,f1_,ta,tb,[(0,(0,-4.9,1.5),(0,0,1.3),27),(1,(0,-4.3,1.5),(0,0,1.3),27)],wi=(-70,0),wo=(60,0))
@esc(j1,k0)
def s_j1(f0_,f1_,ta,tb):
    salon(f0_,f1_,ang=1.0); altavoz((-.95,2.0,1.95),.15,.9); cyl(mat('#6a727a',.4,.6),.03,1.1,(-.95,2.1,2.7)); bp=lambda t:.5+.5*math.sin((t-ta)*2*PI*2.0)
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_breathe_01',f=10+(t-ta)*25,loc=(-.28,.2,0),rz=.03,key={**serio(1.1),'AU_41_LidDroop':.7},ov={'Neck':(0,0,-.03),'Head':(0,.0,-.06)}))
    box(mat('#7a5230',.6),.7,.6,.72,(.5,.25,.36)); q=ganso((.5,.2,.72)); posg(q,f0_,f1_,lambda t:dict(loc=(.5,.2,.72+.02*bp(t)),rz=.15,cu=.45*bp(t)-.1,cy=.35*math.sin((t-ta)*2*PI),pico=.35*bp(t)))
    p=Persona('Female_Adult_01'); p.bake(f0_,f1_,lambda t:dict(a='f_idle_yawn_01',f=60+(t-ta)*30,loc=(1.25,1.7,0),rz=-.4)); p=Persona('Male_Adult_13'); p.bake(f0_,f1_,lambda t:dict(a='m_idle_waiting_01',f=60+(t-ta)*30,loc=(-1.5,1.3,0),rz=.5))
    camara(f0_,f1_,ta,tb,[(0,(.15,-2.6,1.55),(.08,.2,1.42),32),(1,(.12,-1.85,1.55),(.1,.2,1.46),32)],wi=(60,0),wo=(-70,0)); foco(2.3,2.8)
@esc(k0,k1)
def s_k0(f0_,f1_,ta,tb):
    espacio((58,0,-30),5); tierra(60,(0,110,-70),(.3,0,2.2)); g=capsula(); mover(g,f0_,f1_,lambda t:(0,0,1.5*(t-ta)),lambda t:(0,0,.1*(t-ta))); cable(None,-200,300,.05,m=mcab(.3)); NN=['Female_Adult_01',HE,'Business_Male_01','Female_Party_02','Male_Adult_04','Male_Adult_13','Pilot_Male_01','Male_Adult_06','Business_Female_04','Male_Adult_12']
    for i,n in enumerate(NN):
        a=-PI/2+(-.95+1.9*((i%5)+.5)/5)*1.0; r=1.22 if i<5 else .72; f_='Female' in n; p=Persona(n,par=g); p.bake(f0_,f1_,lambda t,i=i,a=a,r=r,f_=f_:dict(a=('f_cheer_01' if f_ else ['m_wave_01','m_cheer_01','m_cheer_03'][i%3]),f=15+i*9+(t-ta)*30,loc=(r*math.cos(a),r*math.sin(a),1.53),rz=a+PI/2,key=SO))
    camara(f0_,f1_,ta,tb,[(0,(-4,-10,1.6),(0,0,2.9),30),(1,(-1.5,-7.6,2.7),(0,0,3.6),30)],wi=(70,0),wo=(0,60))
@esc(k1,l0)
def s_k1(f0_,f1_,ta,tb):
    espacio((58,0,40),5.5); e=tierra(60,(0,100,-38),(.35,0,2.4)); mover(e,f0_,f1_,None,lambda t:(.35,0,2.4+.03*(t-ta))); pa=mat('#dcd6ca',.7); gr=mat('#8b939b',.3,.8); R=1.75
    vs=[];fs=[];n=72
    for i in range(n): a=2*PI*i/n; ca,sa=math.cos(a),math.sin(a); k=1/max(abs(ca)/4.2,abs(sa)/5.5); vs+=[(R*ca,0,1.75+R*sa),(k*ca,0,1.75+k*sa)]
    for i in range(n): j=(i+1)%n; fs.append((2*i,2*i+1,2*j+1,2*j))
    mesh(vs,fs,pa,None,(0,1.6,0)); lathe(gr,[(R-.06,-.15),(R+.16,-.15),(R+.2,0),(R+.16,.1),(R-.06,.1),(R-.06,-.15)],(0,1.6,1.75),(PI/2,0,0),seg=96); [cyl(mat('#c9ced3',.25,.9),.035,.06,((R+.08)*math.cos(a),1.42,1.75+(R+.08)*math.sin(a)),(PI/2,0,0),seg=10) for a in np.linspace(0,2*PI,25)[:-1]]
    plano(mtex('hardwood2_diffuse.jpg',.5,.35,bumpf='hardwood2_bump.jpg',bs=.1),12,9,(0,-2.9,0)); punto((-2.6,-1.5,2.6),70,.5,'#ffdcae'); punto((2.4,-2.5,2.4),50,.5,'#ffe6c8'); box(mat('#7a5230',.6),.9,.5,.5,(.75,.85,.25))
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=10+(t-ta)*30,loc=(-.45,.45,0),rz=PI-.25,ik={'L':((-.0+.05*math.sin(t*3),1.35,1.9),ease((t-ta-.25)/.3))},pole={'L':(.5,0,-1)})); q=ganso((.75,.85,.5)); posg(q,f0_,f1_,lambda t:dict(rz=PI+.15,cu=-.1+.08*math.sin(t*4),cy=.3*math.sin(t*2.3)))
    camara(f0_,f1_,ta,tb,[(0,(.5,-3.6,1.5),(.0,1,1.62),27),(1,(.1,-2.6,1.55),(.05,1,1.68),27)],wi=(0,-60),wo=(-70,0))
# ================= L: el proyecto real =================
def sala(f0_,f1_):
    cielo('noche'); ciudad(26,20,5,luz=1.5,ancho=90,hm=55); ciudad(60,18,9,luz=1.3,ancho=150,hm=80); plano(mat('#3a2a20',.35,var=.1),14,14); wd=mtex('hardwood2_diffuse.jpg',.5,.3,tint='#9a6a48'); box(wd,3.4,1.9,.1,(0,.2,.82),bev=.03); [box(mat('#2a2320',.4),.2,1.5,.78,(x,.2,.39)) for x in(-1.2,1.2)]; nr=mat('#1a1d21',.4,.5); [box(nr,.08,.08,3.6,(x,3.2,1.8)) for x in(-4,-2,0,2,4)]; box(nr,9,.1,.12,(0,3.2,1.1)); box(mat('#14161a',.9),12,9,.1,(0,0,3.5),bev=0)
    for x in(-1.1,0,1.1): cyl(nr,.008,1.0,(x,.2,3.0),seg=6); lathe(nr,[(.04,.16),(.2,0),(.19,0),(.03,.15)],(x,.2,2.42)); sph(mat('#ffdca0',.5,0,25),.05,(x,.2,2.44),seg=12); punto((x,.2,2.36),45,.08,'#ffd9a0')
    area((0,-3,2.6),(0,.5,1.1),60,2.5,'#ffe2bd'); pl=mat('#123f8f',.75); plano(pl,2.2,1.3,(0,.15,.875)); li=mat('#dfe9ff',.7,0,.5); [tubo(li,[(-1.02+k*.0,-.42+i*.14,.878),(1.02,-.42+i*.14,.878)],.0012,None,2) for k in(0,) for i in range(9)]; [tubo(li,[(-1.02+i*.17,-.46,.878),(-1.02+i*.17,.74,.878)],.0012,None,2) for i in range(13)]; texto('SPACE ELEVATOR',li,.11,(-.45,-.33,.882),(0,0,0)); tubo(li,[(.3*math.cos(a)-.0,.2+.3*math.sin(a),.88) for a in np.linspace(0,2*PI,49)[:-1]],.004,None,3,True)
def maqueta(loc=(0,.25,.88)):
    g=E(None,loc); cyl(mat('#1f6fa8',.1,coat=1),.44,.03,(0,0,.015),par=g,seg=64); p=plataforma(g,0,.0125); p.location=(0,0,.045); cable(g,.25,1.55,.006,m=mcab(1.6)); c_=capsula(g); c_.scale=(.028,)*3; return g,c_
@esc(l0,l1)
def s_l0(f0_,f1_,ta,tb):
    sala(f0_,f1_); g,c_=maqueta(); mover(c_,f0_,f1_,lambda t:(0,0,.35+.45*(t-ta)))
    for n,x,y,r,a,f_ in [('Business_Male_01',-1.15,1.45,.5,'m_gestic_talk_neutral_01',30),('Business_Female_04',1.2,1.45,-.5,'f_gestic_talk_excited_01',20),('Business_Male_02',.1,1.75,.0,'m_gestic_thoughtful_01',120)]: p=Persona(n); p.bake(f0_,f1_,lambda t,x=x,y=y,r=r,a=a,f_=f_:dict(a=a,f=f_+(t-ta)*30,loc=(x,y,0),rz=r,ov={'Spine1':(0,0,-.1)}))
    camara(f0_,f1_,ta,tb,[(0,(-1.5,-3.1,2.0),(0,.5,1.38),30),(1,(-.3,-2.5,1.72),(0,.6,1.4),30)],wi=(70,0),wo=(0,-60))
@esc(l1,l2)
def s_l1(f0_,f1_,ta,tb):
    cielo('noche',sem=4); sol((60,0,-150),.35,'#8fb0ff',2); oceano(160,.7,.8,13,3,f0_,f1_,c='#04121f',loc=(0,90,0),vel=1); g=plataforma(None,6); g.rotation_euler=(0,0,.5); g.location=(0,0,1.2); cable(None,17,900,.16,m=mat('#bfe4ff',.5,0,9)); k=capsula(); k.scale=(1.5,)*3; mover(k,f0_,f1_,lambda t:(0,0,19+12*(t-ta))); punto((0,-2.5,0),1500,.5,'#ffe0b0',k); [punto((0,-3,30+i*25),9000,1,'#8fd0ff') for i in range(4)]
    R=random.Random(3); [sph(mat('#ffd890' if R.random()<.6 else '#ff6a4a',.5,0,40),R.uniform(.25,.6),(R.uniform(-130,130),R.uniform(190,260),R.uniform(1,9)),seg=8) for i in range(120)]
    for (x,y,rz) in((-34,8,.4),(38,20,-.6)): b=E(None,(x,y,.3),(0,0,rz)); box(mat('#e8ebee',.4),9,2.6,1.6,(0,0,.6),par=b,bev=.3); box(mventanas('#e8ebee','#21405c',.9,.9,luz=8),4,2.0,1.6,(-1,0,2.1),par=b,bev=0); punto((0,-3,3),900,.5,'#ffd9a0',b)
    camara(f0_,f1_,ta,tb,[(0,(-30,-95,9),(0,0,22),28),(1,(-12,-88,10),(0,0,25),28)],wi=(0,-60),wo=(70,0),mano=.1)
@esc(l2,m0)
def s_l2(f0_,f1_,ta,tb):
    sala(f0_,f1_); g,c_=maqueta(); mover(c_,f0_,f1_,lambda t:(0,0,.35+.3*(t-ta)))
    for n,x,y,r,a,f_ in [('Business_Male_01',-1.1,1.4,.45,'m_claphands_01',30),('Business_Female_04',1.15,1.4,-.45,'f_claphands_01',40),('Business_Male_02',.05,1.7,.0,'m_cheer_01',40)]: p=Persona(n); p.bake(f0_,f1_,lambda t,x=x,y=y,r=r,a=a,f_=f_:dict(a=a,f=f_+(t-ta)*30,loc=(x,y,0),rz=r,key=SO))
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_claphands_01',f=20+(t-ta)*30,loc=(-1.75,.5,0),rz=1.1,key=SO)); q=ganso((.95,-.35,.87)); posg(q,f0_,f1_,lambda t:(lambda k:dict(loc=(.95,-.35,.87),rz=-2.2,cu=.25+.35*k,hy=0,pico=.3*k))(.5+.5*math.sin(t*6)))
    camara(f0_,f1_,ta,tb,[(0,(1.6,-3.1,2.0),(-.05,.6,1.38),30),(1,(.4,-2.9,1.75),(-.05,.6,1.38),30)],wi=(70,0),wo=(0,60))
# ================= M: el fallo =================
@esc(m0,m1)
def s_m0(f0_,f1_,ta,tb):
    lab(); h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=40+t*20,loc=(.6,-.1,0),rz=-1.0,key=sus(.35),ov={'Head':(0,0,0)})); s=Persona('Medical_Male_03'); s.bake(f0_,f1_,lambda t:dict(a='m_gestic_shrug_01',f=cl((t-ta-.1)*36,0,54),loc=(-.5,.1,0),rz=.55,key={'AK_03_BrowInnerUp':1,'AK_46_MouthStretchLeft':.7,'AK_47_MouthStretchRight':.7})); q=ganso((.1,-.75,0)); posg(q,f0_,f1_,lambda t:dict(rz=-.9+1.5*ease((t-ta-.5)/.25),cu=-.2))
    camara(f0_,f1_,ta,tb,[(0,(.5,-4.1,1.5),(0,0,1.2),29),(1,(.2,-3.2,1.5),(0,0,1.28),29)],wi=(0,-60),wo=(70,0))
@esc(m1,m2)
def s_m1(f0_,f1_,ta,tb):
    cielo('dia',fuerza=.35); plano(mat('#8c8f8f',.35,var=.15,sc_=.5),120,200,(0,60,0)); pa=mat('#a9b2b8',.7,.1); [box(pa,.3,200,16,(x,60,8),bev=0) for x in(-15,15)]; box(pa,32,.3,16,(0,110,8),bev=0); box(mat('#59626a',.8),32,200,.2,(0,60,16),bev=0)
    for y in range(-8,110,8): box(mat('#4d565e',.5,.5),.5,.5,16,(-14.6,y,8)); box(mat('#4d565e',.5,.5),.5,.5,16,(14.6,y,8)); box(mat('#4d565e',.5,.5),30,.4,.6,(0,y,15.2)); [box(mat('#ffffff',.5,0,10),3.2,.7,.1,(x,y+4,14.6),bev=0) for x in(-7,0,7)]
    for y in(-4,14,34): area((0,y,14),(0,y+4,0),2200,8)
    for i in range(7):
        for x in(-8.6,8.6): carrete(None,(x,6+i*11,0),1.2 if x<0 else -1.2,R=4.3,an=4.2,lleno=0)
    for i in range(3): carrete(None,(0,26+i*18,0),1.0-.9*i,R=4.3,an=4.2,lleno=0)
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_look_around_01',f=10+(t-ta)*34,loc=(-.3,.5,0),rz=PI-.1)); q=ganso((.9,.3,0)); posg(q,f0_,f1_,lambda t:dict(rz=PI+.3,cu=-.3,cy=.5*math.sin(t*3)))
    camara(f0_,f1_,ta,tb,[(0,(.3,-3.2,1.3),(0,4,1.9),24),(.45,(.3,-7.5,3.2),(0,6,3.2),22),(1,(.2,-10.5,4.4),(0,8,3.8),22)],wi=(-70,0),wo=(-60,0),shake=None)
def mesa(loc=(0,0,0)): box(mat('#f0f3f4',.3,coat=.3),2.2,.75,.05,(loc[0],loc[1],.9)); box(mat('#2f6f78',.45),2.0,.6,.86,(loc[0],loc[1]+.05,.44))
@esc(m2,m3)
def s_m2(f0_,f1_,ta,tb):
    lab(); mesa((0,0,0)); tp=lambda t:-2.0*outb((t-ta-.25)/.4); cj=mat('#3a2016',.35,bump=.15,coat=.5); te=mat('#7a1424',.95,bump=.4,sc_=40); box(cj,.78,.3,.07,(0,-.1,.96),bev=.02); box(te,.72,.24,.03,(0,-.1,.99),bev=.01); tapa=E(None,(0,.05,.995)); box(cj,.78,.3,.05,(0,-.15,.025),par=tapa,bev=.02); box(te,.72,.24,.01,(0,-.15,-.004),par=tapa); mover(tapa,f0_,f1_,None,lambda t:(tp(t),0,0)); tubo(mat('#08090a',.25,.4),[(-.25+.5*i/20,-.1+.006*math.sin(i*.9),1.012) for i in range(21)],.0032)
    punto((0,-.35,1.25),6,.05,'#ffe2b0'); s=Persona('Medical_Male_03'); s.bake(f0_,f1_,lambda t:(lambda k:dict(a='m_idle_neutral_01',f=30+t*10,loc=(-.1,.72,0),rz=0,key=SO,ov={'Head':(0,0,-.25),'Spine1':(0,0,-.1)},ik={'R':(-.40,lerp(.02,.3,k),lerp(1.0,1.22,k)),'L':(.40,lerp(.02,.3,k),lerp(1.0,1.22,k))}))(ease((t-ta-.25)/.4)))
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=30+t*10,loc=(.85,.55,0),rz=-.8,key=sus(.6),ov={'Head':(0,0,-.3),'Spine1':(0,0,-.3)})); q=ganso((-.85,.15,.925)); posg(q,f0_,f1_,lambda t:dict(loc=(-.85,.1,.925),rz=1.35,cu=.4+.2*ease((t-ta-.4)/.3)))
    camara(f0_,f1_,ta,tb,[(0,(.25,-2.0,1.85),(0,.1,1.25),30),(1,(.1,-1.25,1.7),(0,0,1.12),30)],wi=(60,0),wo=(0,0))
@esc(m3,fin+.2)
def s_m3(f0_,f1_,ta,tb):
    lab(); mesa((0,0,0)); tb_=w(13,'this')+.95; A0=V((-.25,-.05,1.27)); B0=V((.25,-.05,1.27)); gn=m3-0+1.28; k=lambda t:ease((t-gn)/.12); k2=lambda t:ease((t-gn-.22)/.16)
    s=Persona('Medical_Male_03'); s.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=30+t*10,loc=(-.05,.68,0),rz=0,key=SO if t<gn+.25 else sus(1.2),ov={'Head':(0,0,-.06+.0*k2(t)),'Spine1':(0,0,-.06)},ik={'R':(-.31,.0,1.24),'L':(.31,.0,1.24)},puno={'R':.9,'L':.9}))
    h=Persona(HE); h.bake(f0_,f1_,lambda t:dict(a='m_idle_neutral_01',f=30+t*10,loc=(.74,.5,0),rz=-.75-.15*k2(t),key=serio(1) if t<gn+.25 else sus(1),ov={'Head':(0,0,-.08)}))
    q=ganso((-.62,-.12,.925)); posg(q,f0_,f1_,lambda t:dict(loc=(lerp(-.62,-.5,k(t))-.08*k2(t),-.12,.925),rz=lerp(1.2,1.45,k(t))-.9*ease((t-gn-.6)/.2),cu=lerp(.05,.42,k(t))-.55*k2(t),pico=.5*(k(t)-ease((t-gn-.1)/.05))+.35*max(0,math.sin((t-gn)*22))*(t>gn+.3)))
    m=mat('#08090a',.25,.4); n=18
    def P(i,t): 
        u=i/n; p=A0.lerp(B0,u)+V((0,0,.008*math.sin(u*9+t*3)-.02*math.sin(u*PI))); b=q_boca(t); f=b+V((-.02-.10*u*.6,-.02*math.sin(u*5),-.30*u-.02)); z=k2(t); return p.lerp(f,z)
    def q_boca(t): return V((lerp(-.33,-.50,k2(t)),-.13,lerp(1.30,1.55,k2(t))))
    for i in range(n): o=cyl(m,.0042,1,seg=6); mover(o,f0_,f1_,lambda t,i=i:(P(i,t)+P(i+1,t))/2,lambda t,i=i:(P(i+1,t)-P(i,t)).to_track_quat('Z','Y').to_euler(),lambda t,i=i:(1,1,(P(i+1,t)-P(i,t)).length*1.1))
    camara(f0_,f1_,ta,tb,[(0,(.15,-2.6,1.66),(.06,.2,1.44),31),(.3,(.1,-2.15,1.64),(.06,.2,1.46),31),(1,(.07,-1.95,1.62),(.06,.2,1.47),31)])
