import sys; sys.path.insert(0,'/home/claude/sh/sculpt')
import people as P, numpy as np
from sculpt import smin,smax,ell,cap,poly,ss,mirror
P.OUT.clear(); put,build=P.put,P.build; g=lambda a,s:np.exp(-(a/s)**2)
def shade(a): return (.42+.65*np.clip(a,0,1)**.9)[:,None]
def col(base,dark=None,belly=None,stripe=0,mask=None,fy=None):
    B=np.array(base);
    def f(v,a):
        x,y,z=v.T; C=np.tile(B,(len(v),1)).astype(float)
        if stripe: s=ss(.25,.75,.5+.5*np.sin(stripe*z+3*np.sin(9*y)+1.2*np.sin(14*x))); C=C*(1-s[:,None])+np.array(dark)*s[:,None]
        if mask is not None: C=mask(v,C)
        return C*shade(a)
    return f
W=np.array([.95,.93,.90])
def mix(C,c,k): k=np.clip(k,0,1)[:,None]; return C*(1-k)+np.array(c)*k
# ---- gato
cb=lambda p:smin(smin(poly(p,[(0,.235,-.17),(0,.25,.0),(0,.25,.13)],[.088,.092,.080],.05),poly(p,[(0,.25,.13),(0,.32,.20)],[.075,.052],.04),.05),ell(mirror(p),(.052,.20,-.17),(.045,.075,.065)),.04)
catb=lambda v,C:mix(C,W,ss(.215,.17,v[:,1])+g(v[:,0],.05)*ss(.14,.19,v[:,2])*ss(.33,.27,v[:,1]))
put('cat_body',build(cb,(-.14,.10,-.30),(.14,.42,.28),.0062,6000,(.02,.05),1,col([.56,.56,.60],[.30,.30,.34],stripe=52,mask=catb)))
def ch(p):
    m=mirror(p); f=ell(p,(0,0,0),(.112,.092,.092)); f=smin(f,ell(m,(.055,-.030,.035),(.052,.042,.045)),.03); f=smin(f,ell(m,(.020,-.026,.080),(.026,.021,.022)),.012); f=smin(f,ell(p,(0,-.052,.066),(.026,.018,.020)),.012)
    e=smax(poly(m,[(.062,.052,-.005),(.092,.138,-.012)],[.046,.008],.01),np.abs(p[2]+.012)-.020,.012); e=smax(e,-poly(m,[(.066,.06,.020),(.088,.115,.010)],[.026,.004],.01),.008); return smin(f,e,.018)
def cm(v,C):
    x,y,z=v.T; C=mix(C,W,g(y+.035,.028)*ss(.05,.075,z)+ss(-.045,-.07,y)*ss(.0,.04,z)); C=mix(C,[.86,.52,.52],ss(.055,.075,y)*ss(-.008,.004,z)*g(np.abs(x)-.080,.022)*(ss(.0,.01,z-(-.012)))*.9); return C
put('cat_head',build(ch,(-.15,-.11,-.12),(.15,.17,.13),.0042,8000,(.012,.03),1,col([.56,.56,.60],[.30,.30,.34],stripe=0,mask=lambda v,C:cm(v,mix(C,[.30,.30,.34],ss(.4,.8,np.sin(70*v[:,0])*.5+.5)*ss(.03,.06,v[:,1])*ss(.0,.04,v[:,2]))))))
leg=lambda r0,r1,L,pw:(lambda p:smin(poly(p,[(0,0,0),(0,-L*.5,-.006),(0,-L,.0)],[r0,(r0+r1)/2,r1],.02),ell(p,(0,-L-.004,.018),pw),.015))
put('cat_leg',build(leg(.040,.024,.165,(.028,.020,.038)),(-.06,-.22,-.06),(.06,.05,.08),.0042,1600,(.01,.03),1,col([.56,.56,.60],mask=lambda v,C:mix(C,W,ss(-.13,-.16,v[:,1])))))
# ---- perro
db=lambda p:smin(smin(poly(p,[(0,.36,-.26),(0,.38,.0),(0,.39,.20)],[.112,.120,.135],.06),poly(p,[(0,.40,.20),(0,.54,.30)],[.105,.075],.05),.06),ell(mirror(p),(.07,.32,-.26),(.06,.10,.09)),.05)
dm=lambda v,C:mix(C,W,ss(.30,.24,v[:,1])+g(v[:,0],.07)*ss(.20,.30,v[:,2])*ss(.55,.45,v[:,1]))
put('dog_body',build(db,(-.20,.18,-.42),(.20,.66,.42),.0085,6000,(.03,.07),1,col([.78,.52,.27],mask=dm)))
def dh(p):
    m=mirror(p); f=ell(p,(0,.01,-.01),(.118,.108,.118)); f=smin(f,poly(p,[(0,-.030,.08),(0,-.045,.185)],[.070,.050],.04),.05); f=smin(f,ell(m,(.028,-.062,.165),(.034,.030,.050)),.02); f=smin(f,ell(p,(0,-.090,.130),(.036,.018,.055)),.015)
    e=smax(poly(m,[(.095,.075,-.02),(.150,.02,.0),(.150,-.075,.022)],[.035,.045,.036],.03),-1e3,.001); e=ell([m[0],m[1],m[2]],(.142,-.005,.0),(.030,.098,.055)); return smin(f,e,.014)
def dhm(v,C):
    x,y,z=v.T; C=mix(C,[.42,.25,.12],ss(.105,.122,np.abs(x))); return mix(C,W,ss(.10,.14,z)+g(x,.022)*ss(.02,.06,z)*ss(.10,.04,y)+ss(-.06,-.09,y)*ss(-.02,.06,z)*(np.abs(x)<.105))
put('dog_head',build(dh,(-.21,-.14,-.15),(.21,.15,.26),.0055,8000,(.015,.04),1,col([.78,.52,.27],mask=dhm)))
put('dog_leg',build(leg(.056,.036,.27,(.042,.028,.055)),(-.09,-.34,-.09),(.09,.07,.11),.0060,1600,(.015,.04),1,col([.78,.52,.27],mask=lambda v,C:mix(C,W,ss(-.20,-.25,v[:,1])))))
# ---- ardilla / castor: sentados
def sq(p):
    m=mirror(p); f=poly(p,[(0,.09,-.01),(0,.18,.0),(0,.25,.02)],[.078,.066,.045],.05); f=smin(f,ell(m,(.055,.055,.02),(.040,.055,.065)),.03); f=smin(f,ell(m,(.050,.014,.060),(.020,.014,.045)),.012); h=ell(p,(0,.315,.035),(.060,.055,.066)); h=smin(h,ell(p,(0,.300,.090),(.026,.022,.026)),.02); h=smin(h,ell(m,(.036,.372,.018),(.014,.026,.010)),.012); f=smin(f,h,.022)
    return smin(f,poly(m,[(.048,.215,.02),(.056,.165,.055),(.022,.172,.092)],[.022,.018,.014],.01),.012)
sm=lambda c:(lambda v,C:mix(C,c,g(v[:,0],.045)*ss(.03,.055,v[:,2])*ss(.29,.25,v[:,1])+g(v[:,1]-.292,.022)*ss(.075,.095,v[:,2])))
put('squirrel',build(sq,(-.12,-.02,-.11),(.12,.42,.14),.0050,8000,(.015,.04),1,col([.66,.36,.18],mask=sm(W))))
def tail(p):
    f=poly(p,[(0,.03,-.05),(0,.05,-.16),(0,.20,-.215),(0,.36,-.19),(0,.42,-.13),(0,.39,-.085)],[.022,.050,.066,.066,.045,.018],.04); return f+.005*np.sin(60*p[1]+20*p[2])
put('sq_tail',build(tail,(-.09,-.04,-.31),(.09,.50,-.03),.0060,4000,(.02,.04),1,col([.70,.40,.20])))
def bv(p):
    m=mirror(p); f=poly(p,[(0,.15,-.01),(0,.27,.0),(0,.38,.02)],[.150,.125,.09],.08); f=smin(f,ell(m,(.09,.035,.07),(.040,.024,.075)),.02); h=ell(p,(0,.48,.03),(.105,.092,.100)); h=smin(h,ell(p,(0,.455,.105),(.056,.042,.046)),.03); h=smin(h,ell(m,(.078,.555,.0),(.024,.026,.014)),.014); f=smin(f,h,.04)
    f=smin(f,poly(m,[(.10,.34,.02),(.125,.25,.08),(.055,.24,.145)],[.040,.034,.026],.02),.02); return f
put('beaver',build(bv,(-.20,-.02,-.20),(.20,.62,.20),.0075,8000,(.02,.06),1,col([.46,.29,.17],mask=lambda v,C:mix(C,[.72,.53,.36],g(v[:,0],.08)*ss(.05,.10,v[:,2])*ss(.38,.30,v[:,1])+g(v[:,1]-.455,.035)*ss(.09,.12,v[:,2])))))
def pg(p):
    m=mirror(p); f=poly(p,[(0,.17,0),(0,.36,.0),(0,.50,.01)],[.155,.130,.095],.08); f=smin(f,ell(p,(0,.585,.015),(.098,.088,.095)),.05); f=smin(f,poly(m,[(.13,.42,0),(.185,.30,-.01),(.180,.20,-.02)],[.030,.030,.016],.02),.015); return smin(f,ell(m,(.065,.015,.06),(.050,.018,.080)),.012)
def pc(v,C):
    x,y,z=v.T; C=mix(C,W,ss(.055,.085,z+.10*0)*ss(.13,.09,np.abs(x))*ss(.66,.55,y)); return mix(C,[.95,.55,.15],ss(.045,.030,y)*ss(.02,.05,z))
put('penguin',build(pg,(-.24,-.02,-.20),(.24,.70,.18),.0075,7000,(.02,.06),1,col([.10,.11,.15],mask=pc)))
# ---- niños: cara redonda y pelo rizado
P.G0=.036
CH=dict(w=1.10,jaw=.66,nose=.44,nl=.62,brow=.12,lip=.72,neck=.60,cheek=1.55,blush=1.7,lipc=.45); CG=dict(CH,w=1.06,jaw=.62,nose=.40,lip=.85,lipc=.8)
hb=((-.60,-1.02,-.60),(.60,.68,.66))
def kidf(q):
    def f(p):
        m=mirror(p); a=P.headf(p,q); a=smin(a,ell(m,(.205,-.185,.235),(.150,.135,.125)),.12); return smin(a,ell(p,(0,-.40,.255),(.13,.10,.12)),.12)
    return f
put('h_c1',build(kidf(CH),*hb,.0135,13000,(.03,.07,.14),P.K,lambda v,a:P.hcol(v,a,CH),True)); put('h_c2',build(kidf(CG),*hb,.0135,13000,(.03,.07,.14),P.K,lambda v,a:P.hcol(v,a,CG),True))
R=np.random.default_rng(5); C=[]
for i in range(150):
    t=np.arccos(1-1.55*(i+.5)/150); a=i*2.39996; d=np.array([np.sin(t)*np.sin(a),np.cos(t),np.sin(t)*np.cos(a)]); c=np.array([0,.13,-.06])+d*np.array([.455,.525,.50])
    lim=.33 if c[2]>.12 else (.33-(.12-c[2])*2.6 if c[2]>-.05 else -.30)
    if c[1]<lim or (abs(c[0])>.36 and c[1]<.10 and c[2]>-.08): continue
    C.append((c,R.uniform(.085,.125)))
def curls(p):
    x,y,z=p; f=P.skull(p,.028); f=smax(f,(np.where(z>.05,.36,np.where(z>-.08,.10,-.30))-y)*.8,.05); f=smax(f,-ell(mirror(p),(.47,-.02,.02),(.10,.15,.13)),.03)
    for c,r in C: f=smin(f,np.sqrt((x-c[0])**2+(y-c[1])**2+(z-c[2])**2)-r,.022)
    return f+.004*np.sin(70*x+30*y)*np.sin(60*y+40*z)
put('r_curl',build(curls,(-.72,-.6,-.80),(.72,.92,.72),.0145,14000,(.03,.08),P.K))
def pony(p):
    x,y,z=p; f=P.hair_bun(p); t=poly(p,[(0,.36,-.50),(0,.46,-.68),(0,.26,-.86),(0,-.06,-.86),(0,-.30,-.74)],[.07,.13,.15,.12,.03],.05)+.012*np.sin(46*x+6*y); return smin(f,t,.03)
put('r_pony',build(pony,(-.66,-1.0,-1.08),(.66,.86,.74),.0150,12000,(.03,.08),P.K))
P.save('pets.bin')
