import numpy as np, sys, json, struct
sys.path.insert(0,'/home/claude/film/sculpt')
from sculpt import smin,smax,ell,cap,poly,ss,mirror,fold
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
import fast_simplification as fs
K=.31  # unidades de cara -> mundo
YM=-.262; G0=.036
# ================= CABEZA =================
def headf(p,q):
    x,y,z=p; m=mirror(p); W=q.get('w',1); f=ell(p,(0,.11,-.05),(.415*W,.49,.475)); f=smin(f,ell(p,(0,-.13,.10),(.325*W,.42,.35)),.13)
    jw=q.get('jaw',1); f=smin(f,ell(m,(.15*W*jw,-.385,.13),(.155*jw,.125,.20)),.13); f=smin(f,ell(p,(0,-.47,.30+.04*q.get('chin',0)),(.12*jw,.10,.105+.03*q.get('chin',0))),.09)
    if q.get('fat',0): F=q['fat']; f=smin(f,ell(m,(.21,-.28,.17),(.17*F,.17*F,.19*F)),.12); f=smin(f,ell(p,(0,-.60,.13),(.27*F,.15*F,.23*F)),.12)
    ck=q.get('cheek',1); f=smin(f,ell(m,(.215*W,-.075,.28),(.125,.11,.10*ck)),.10); f=smin(f,ell(p,(0,.30,.26),(.31*W,.18,.17)),.10)
    es=.112; f=smax(f,-ell(m,(.168,.07,.455),(.128,.092,.125)),.055)
    bw=q.get('brow',1); f=smin(f,cap(m,(.05,.185,.435),(.30,.165,.30),.030*bw,.024*bw),.055)
    n=q.get('nose',1); nl=q.get('nl',1); f=smin(f,poly(p,[(0,.20,.425),(0,.07,.455+.03*q.get('hump',0)),(0,-.075*nl,.50+.05*n)],[.036,.040*n**.5,.058*n],.05),.045)
    f=smin(f,ell(m,(.058*n,-.088*nl,.475+.02*n),(.047*n,.040,.05)),.025); f=smax(f,-ell(m,(.030*n,-.125*nl,.505+.02*n),(.016,.014,.03)),.012)
    f=smin(f,ell(p,(0,-.262,.365),(.155,.115,.10)),.06)
    lp=q.get('lip',1); up=poly(m,[(0,-.226,.468),(.05,-.219,.462),(.145,-.255,.385)],[.024*lp,.026*lp,.010]); dn=poly(m,[(0,-.302,.458),(.06,-.300,.445),(.138,-.268,.385)],[.032*lp,.028*lp,.010]); f=smin(f,up,.02); f=smin(f,dn,.02)
    f=smax(f,-ell(p,(0,-.168,.505),(.018,.032,.025)),.02); f=smax(f,-ell(p,(0,-.365,.455),(.09,.024,.03)),.04)
    ag=q.get('age',0)
    if ag: f=smax(f,-poly(m,[(.085,-.10,.46),(.165,-.19,.40),(.185,-.29,.34)],[.004,.010,.004]) ,.035*ag); f=smax(f,-poly(m,[(.10,-.03,.42),(.17,-.045,.40),(.24,-.02,.35)],[.004,.010,.004]),.03*ag); f=f+ag*.006*np.sin(70*y)*np.exp(-((y-.33)/.09)**2)*(z>.2)
    # orejas
    e=ell(m,(.415*W,-.0,-.03),(.045,.115,.075)); e=smax(e,-ell(m,(.45*W,.01,-.01),(.03,.07,.04)),.02); f=smin(f,e,.035)
    # cuello
    nk=q.get('neck',1); f=smin(f,cap(p,(0,-.95,-.12),(0,-.42,-.08),.21*nk,.20*nk),.09)
    # boca abierta esculpida (rendija)
    f=smax(f,-ell(p,(0,YM,.36),(.143,G0/2,.17)),.006)
    return f
def g(a,s): return np.exp(-(a/s)**2)
def disp(v): # v en unidades de cara; devuelve morphs
    x,y,z=v.T; ax=np.abs(x); sx=np.sign(x); O=np.zeros_like(v); M={}
    slit=YM; up=(y>slit); near=(1-ss(.13,.24,ax))*ss(.12,.24,z)
    d=O.copy(); wl=near*g(y-YM,.11)*(1-ss(.10,.155,ax)*.9); d[:,1]=np.where(up,-1,1)*G0*.52*wl; M['close']=d
    d=O.copy(); jw=np.where(up,0,1)*ss(-.12,.10,z)*(1-ss(.45,.95,-y-.0)*.85); jw=jw*np.where(near>.02,1,ss(.0,.10,YM-y+.05)); a=.42; Y,Z=y+.08,z+.02; d[:,1]=jw*(Y*np.cos(a)-Z*np.sin(a)-Y); d[:,2]=jw*(Y*np.sin(a)+Z*np.cos(a)-Z); d[:,1]+=np.where(up,1,0)*near*g(y-YM,.07)*.012; M['jaw']=d
    c=g(ax-.15,.075)*g(y-YM,.09)*ss(.1,.25,z); ck=g(ax-.22,.10)*g(y+.12,.10)*ss(.05,.2,z)
    d=O.copy(); d[:,0]=sx*(c*.045); d[:,1]=c*.055+ck*.028; d[:,2]=-c*.022+ck*.02; M['smile']=d
    d=O.copy(); d[:,1]=-c*.055+g(ax,.08)*g(y+.30,.05)*ss(.2,.35,z)*.012; d[:,0]=sx*c*.01; M['sad']=d
    d=O.copy(); L=(1-ss(.10,.20,ax))*g(y-YM,.10)*ss(.2,.33,z); d[:,0]=-x*L*.42; d[:,2]=L*.035; M['o']=d
    b=g(y-.19,.075)*ss(.12,.28,z)*(1-ss(.30,.40,ax))
    d=O.copy(); d[:,1]=b*.055; M['bup']=d
    inn=g(ax-.06,.09); d=O.copy(); d[:,1]=-b*(.010+.050*inn)+b*.02*ss(.2,.3,ax); d[:,0]=-sx*b*inn*.018; d[:,2]=b*inn*.012; M['bang']=d
    d=O.copy(); d[:,1]=b*(.055*inn-.022*ss(.17,.29,ax)); M['bsad']=d
    return M
def hcol(v,ao,q): # rubor, labios
    x,y,z=v.T; ax=np.abs(x); C=np.ones((len(v),3)); r=.55*g(ax-.22,.10)*g(y+.09,.09)*ss(.1,.25,z)+.45*g(ax,.07)*g(y+.08,.06)*ss(.42,.5,z)+.35*ss(.38,.43,ax); r*=q.get('blush',1)
    C*=1-r[:,None]*np.array([0,.20,.22]); lp=(1-ss(.125,.15,ax))*(g(y+.224,.024)+g(y+.302,.032))*ss(.36,.41,z); lp=np.clip(lp,0,1)*q.get('lipc',.8); C*=1-lp[:,None]*np.array([.10,.42,.40])
    ins=(np.abs(y-YM)<G0*.45)&(ax<.14)&(z<.44)&(z>.15); C[ins]*=.22
    return C*(.45+.62*np.clip(ao,0,1)**.9)[:,None]
# ---- pelo ----
def skull(p,k=0): return smin(ell(p,(0,.11,-.05),(.415+k,.49+k,.475+k)),ell(p,(0,-.13,.0),(.33+k,.42+k,.30+k)),.13)
def hair_man(p,part=-.15,vol=1,back=-.34):
    x,y,z=p; m=mirror(p); top=ss(.12,.42,y); s=skull(p,.018+.030*vol*top); dx=np.abs(x-part)
    ph=22*(z*.85+y*.55)+9*np.sqrt(dx+.02)+3*np.sin(4*x+3*y); w=(.013*np.sin(ph)+.006*np.sin(2.7*ph+5*x)+.004*np.sin(6.1*ph))*(.45+.75*top)
    f=s-w-.030*vol*g(x-part-.16,.26)*g(z-.20,.34)*top+.030*g(x-part,.022)*top
    line=.325-.035*g(x-part-.2,.16)+.030*np.sin(23*x+2)*.5; lim=np.where(z>-.02,line-3.4*np.maximum(m[0]-.335,0)+.02,-9.); f=smax(f,(lim-y)*.8,.022)
    f=smax(f,(back-y)*.8+.85*np.maximum(z+.10,0)*(y<.12),.05); f=smax(f,-ell(m,(.44,-.02,-.01),(.09,.15,.11)),.03); return f
def hair_side(p):
    x,y,z=p; s=skull(p,.036); w=.011*np.sin(42*(y+.5*z)+8*x)+.005*np.sin(100*(y+.4*z)); f=s-w; f=smax(f,(y-.17-.10*(z<-.2)),.05); f=smax(f,(z-.10-.25*np.maximum(-y,0))*.8,.05); f=smax(f,(-.36-y)*.8,.05); f=smax(f,-ell(mirror(p),(.44,-.01,.0),(.07,.13,.10)),.03); return f
def hair_boy(p):
    x,y,z=p; s=skull(p,.075); th=np.arctan2(x,z+.1); w=.045*np.sin(9*th+7*y)*np.cos(6*y+3*x+4*z)+.020*np.sin(38*th+22*y); f=s-w; lim=np.where(z>.05,.255+.05*np.sin(17*x)+.0*z-3*np.maximum(np.abs(x)-.32,0),-9.); f=smax(f,(lim-y)*.8,.03); f=smax(f,(-.30-y)*.8+.7*np.maximum(z+.05,0)*(y<.15),.05); f=smax(f,-ell(mirror(p),(.45,-.02,.0),(.07,.12,.10)),.03); return f
def hair_bun(p):
    x,y,z=p; m=mirror(p); s=skull(p,.046+.034*ss(.0,.35,y)); an=np.arctan2(m[0]+.02,y+.45); w=.010*np.sin(58*an+3*z)+.004*np.sin(140*an+5*z); f=s-w+.022*g(x,.018)*ss(.1,.3,z)
    lim=np.where(z>-.02,.345-1.15*np.maximum(m[0]-.02,0)**1.6,-9.); f=np.where(z>-.02,f+w*(1-ss(.02,.16,y-lim)),f); f=smax(f,(lim-y)*.8,.045); f=smax(f,(-.32-y)*.8+.9*np.maximum(z-.02,0)*(y<.1),.05); f=smax(f,-ell(m,(.44,-.06,.01),(.08,.11,.09)),.03)
    tw=np.arctan2(x,z+.36); b=ell(p,(0,.44,-.32),(.20,.165,.19))-.014*np.sin(9*tw+22*y)-.004*np.sin(40*tw+60*y); return smin(f,b,.03)
def beard(p,ln=.12,full=1):
    x,y,z=p; m=mirror(p); b=ell(p,(0,-.30,.08),(.355,.36+ln*.3,.375+ln*.25)); b=smin(b,ell(p,(0,-.50-ln,.27),(.20,.16+ln*.8,.17)),.12); an=np.arctan2(x,z); w=.011*np.sin(30*an+9*y+2*np.sin(7*y))+.007*np.sin(67*an-13*y)+.004*np.sin(120*an+30*y); f=b-w
    top=np.where(m[0]<.17,-.335+.0*z,-.335+2.1*(m[0]-.17)); top=np.minimum(top,.02); f=smax(f,(y-top)*.75,.03); f=smax(f,-(z-.02+.35*np.minimum(0,y+.15)),.05)
    return f
def mous(p,k=1,droop=.05,curl=0):
    m=mirror(p); x=m[0]; pts=[(.0,-.185,.505),(.07,-.198,.488),(.16,-.225-droop,.415),(.225+.03*k,-.24-droop+curl,.33+.03*curl)]; f=poly(m,pts,[.026*k,.036*k,.026*k,.007],.03); return f+.006*np.sin(70*m[0]+30*p[1])
def brows(p,k=1): m=mirror(p); return poly(m,[(.060,.203,.476),(.15,.230,.460),(.280,.172,.366)],[.021*k,.022*k,.008],.02)+.0025*np.sin(130*m[0]+60*p[1])
def burns(p): m=mirror(p); return ell(m,(.355,-.18,.10),(.075,.17,.10))+.010*np.sin(60*p[1]+20*p[2])
# ================= CUERPO (mundo; torso con origen en la cadera) =================
HY=[-.42,-.30,-.12,0,.08,.2,.31,.365,.405,.45]; 
def tors(p,k=0,fat=0,bust=0):
    x,y,z=p; h=np.clip(y,-.42,.45); rx=np.interp(h,HY,[.13,.135,.14,.135,.127,.142,.150,.120,.062,.045]); rz=np.interp(h,HY,[.10,.105,.108,.100,.093,.103,.098,.075,.052,.043])
    if fat: B=fat*np.exp(-((h-.10)/.15)**2); rx=rx+.05*B; rz=rz+.085*B; zc=.035*B
    else: zc=0
    q=np.sqrt((x/(rx+k))**2+((z-zc+.006)/(rz+k))**2)+1e-6; f=(q-1)*np.minimum(rx,rz)*.85
    m=mirror(p); f=smin(f,ell(m,(.118,.352,-.004),(.052+k,.042+k,.050+k)),.045)
    if bust: f=smin(f,ell(m,(.050,.262,.072),(.050+k*.6,.050+k*.6,.045+k*.6)),.035)
    return f
def coat(p,fat=0):
    x,y,z=p; m=mirror(p); sk=ss(.08,-.42,-y*-1) if False else np.clip((.05-y)/.40,0,1); th=np.arctan2(z,x)
    o=tors(p,.016,fat)-.055*sk-.010*sk*np.sin(9*th+1)-.0022*np.sin(52*y+9*x+14*z)*np.exp(-((y-.08)/.09)**2); i=tors(p,.004,fat)-.055*sk-.010*sk*np.sin(9*th+1); f=smax(o,-i,.004); f=smax(f,-(y+.40),.01); f=smax(f,y-.405,.01)
    V=np.where(y>.10,.006+.235*(y-.10),.006+.30*np.maximum(.04-y,0)); cut=np.where(z>0,V-m[0],-1); f=smax(f,cut,.006); f=smax(f,np.where((z<0)&(y<-.05),.004-m[0],-1),.004)
    # solapas
    lx=.012+.235*np.maximum(y-.10,0); la=np.abs(m[0]-lx-.024)-.024-.010*ss(.2,.3,y); fr=tors(p,.024,fat); l=smax(np.abs(fr)-.005,la,.004); l=smax(l,np.where(z>0.02,-1,1.),.004); l=smax(l,np.maximum(.105-y,y-.40),.004); l=smax(l,-(np.abs(y-.315+.25*(m[0]-.09))-.004-(m[0]<.075)*-1),.002); f=smin(f,l,.004)
    c=np.sqrt((x/.082)**2+((z+.012)/.070)**2); col=smax(np.abs(c-1)*.07-.007,np.abs(y-.405-.018*(z<0))-.022,.006); col=smax(col,np.where((z>.02),.03-m[0],-1),.01); f=smin(f,col,.008)
    for yy in (.085,.045): f=smin(f,ell(p,(.022,yy,np.interp(yy,HY,[0]*10)+.112+.115*fat),(.008,.008,.005)),.002)
    return f
def shirt(p,fat=0): # pechera y cuello
    x,y,z=p; f=tors(p,0,fat); f=smax(f,.02-y,.01); f=smax(f,y-.415,.008); c=np.sqrt((x/.056)**2+((z-.004)/.052)**2); col=smax(np.abs(c-1)*.05-.005,np.abs(y-.422)-.024,.004); col=smax(col,np.where(z>.03,.010-np.abs(x)+.5*(.43-y),-1),.004); return smin(f,col,.006)
def vest(p,fat=0):
    x,y,z=p; m=mirror(p); f=tors(p,.007,fat)-.0015*np.sin(60*y+8*x)*np.exp(-((y-.05)/.06)**2); f=smax(f,-(y+.055-.25*np.maximum(.05-m[0],0)*(z>0)),.006); f=smax(f,y-.385,.01); f=smax(f,np.where(z>0,.24*(y-.20)-m[0],-1),.006); f=smax(f,-ell(m,(.175,.33,0),(.055,.10,.09)),.01)
    for i in range(5): f=smin(f,ell(p,(0,.18-i*.045,.108+fat*.115*np.exp(-((.18-i*.045-.10)/.15)**2)+.0),(.006,.006,.005)),.002)
    return f
def tshirt(p,fat=0): # camisa / blusa de trabajo con arrugas
    x,y,z=p; f=tors(p,.010,fat)-.0045*np.sin(30*(y+.5*np.abs(x))+6*np.sin(7*x))*np.exp(-((y-.10)/.13)**2)-.012*np.exp(-((y-.055)/.03)**2); f=smax(f,-(y+.06),.012); f=smax(f,y-.41,.01); c=np.sqrt((x/.060)**2+((z-.004)/.056)**2); col=smax(np.abs(c-1)*.05-.006,np.abs(y-.412)-.018,.004); col=smax(col,np.where(z>.03,.006-np.abs(x)+.6*(.42-y),-1),.004); return smin(f,col,.006)
def tunic(p,fat=0): # uniforme abotonado
    x,y,z=p; m=mirror(p); sk=np.clip((.04-y)/.25,0,1); f=tors(p,.013,fat)-.030*sk-.002*np.sin(50*y+9*x)*np.exp(-((y-.05)/.07)**2); f=smax(f,-(y+.17),.008); f=smax(f,y-.41,.01); c=np.sqrt((x/.058)**2+((z-.002)/.054)**2); f=smin(f,smax(np.abs(c-1)*.05-.007,np.abs(y-.42)-.024,.004),.006); f=smin(f,ell(m,(.142,.378,0),(.036,.012,.032)),.004)
    return f
def bodice(p,fat=0):
    x,y,z=p; m=mirror(p); f=tors(p,.007,fat,1)-.0018*np.sin(40*x)*(z>0)*(y<.2); f=smin(f,ell(m,(.135,.355,0),(.050,.048,.052)),.02); f=smax(f,-(y+.03),.01); f=smax(f,y-.415,.01); c=np.sqrt((x/.052)**2+((z-.002)/.050)**2); f=smin(f,smax(np.abs(c-1)*.05-.006,np.abs(y-.428)-.022,.004)+.0015*np.sin(60*np.arctan2(x,z)),.006)
    for i in range(6): f=smin(f,ell(p,(0,.33-i*.05,.112-.012*i*(i>2)*.6),(.005,.005,.006)),.002)
    return f
def skirt(p): # con polisón y pliegues; origen cadera, hasta el suelo
    x,y,z=p; h=np.clip((.06-y)/.64,0,1); th=np.arctan2(x,z); rx=.118+.165*h**.8; rz=.092+.17*h**.8; q=np.sqrt((x/rx)**2+((z+.02*h)/rz)**2)+1e-6; fo=.016*h*(fold(11*th+1.3*np.sin(3*th),.75)-.5)*2; f=(q-1)*np.minimum(rx,rz)*.8-fo; f=smin(f,ell(p,(0,-.05,-.135),(.115,.105,.085))-.006*np.sin(22*x+8*y),.05)
    # sobrefalda recogida
    d=np.clip((.05-y)/.40,0,1); rx2=.128+.15*d; rz2=.102+.15*d; q2=np.sqrt((x/rx2)**2+((z+.012)/rz2)**2)+1e-6; ov=(q2-1)*np.minimum(rx2,rz2)*.8-.009*np.sin(26*(y+1.6*x*x))-.004; ov=smax(ov,(-.23+.9*np.abs(x)-.1*(z<0)-y)*.8,.02); f=smin(f,ov,.012); f=smax(f,y-.075,.01); f=smax(f,-(y+.605),.006); return f
def robe(p):
    x,y,z=p; m=mirror(p); h=np.clip((.06-y)/.5,0,1); f=tors(p,.018)-.07*h-.010*h*np.sin(8*np.arctan2(x,z)); f=smax(f,-(y+.44),.01); f=smax(f,y-.41,.01); f=smax(f,np.where(z>0,.35*np.maximum(y-.16,0)-m[0],-1),.008); return f
def uparm(p): # manga superior (eje -y)
    x,y,z=p; f=poly(p,[(0,.0,0),(0,-.10,0),(0,-.195,0)],[.054,.049,.044],.02); return f-.0035*np.sin(75*y+10*x+6*z)*np.exp(-((y+.17)/.05)**2)
def foarm(p):
    x,y,z=p; f=poly(p,[(0,0,0),(0,-.08,.002),(0,-.150,.004)],[.0455,.041,.035],.02); f-=.0035*np.sin(80*y+9*x)*np.exp(-((y+.02)/.04)**2); cf=smax(np.sqrt(x*x+(z-.004)**2)-.0385,np.abs(y+.148)-.014,.004); f=smin(f,cf,.002); return smax(f,-(y+.165),.004)
def cuff(p): x,y,z=p; return smax(np.sqrt(x*x+(z-.004)**2)-.034,np.abs(y+.160)-.012,.004)
def thigh(p,k=1):
    x,y,z=p; f=poly(p,[(0,.02,0),(0,-.12,.0),(0,-.27,.0)],[.074*k,.066*k,.054*k],.03); return f-.003*np.sin(60*y+12*x)*np.exp(-((y+.23)/.05)**2)
def shin(p,k=1):
    x,y,z=p; f=poly(p,[(0,0,0),(0,-.09,-.006),(0,-.235,-.002)],[.0545*k,.052*k,.044*k],.03); f-=.0035*np.sin(62*y+9*x)*(np.exp(-((y+.03)/.04)**2)+np.exp(-((y+.20)/.03)**2)); return smax(f,-(y+.245),.006)
def hips(p,fat=0): 
    x,y,z=p; f=ell(p,(0,-.02,0),(.132+.03*fat,.10,.102+.03*fat)); f=smax(f,y-.07,.01); return f
def shoe(p): # origen tobillo
    x,y,z=p; f=poly(p,[(0,.02,-.012),(0,-.005,.0)],[.042,.043],.02); f=smin(f,poly(p,[(0,-.012,.01),(0,-.020,.065),(0,-.024,.098)],[.041,.036,.027],.03),.02); so=smax(np.sqrt((x/.043)**2+((z-.034)/.106)**2)*.043-.043,np.abs(y+.039)-.006,.003); he=smax(np.sqrt(x*x+(z+.028)**2)-.034,np.abs(y+.040)-.009,.003); f=smin(f,smin(so,he,.002),.002); f=smax(f,-(y+.048),.001); f=smax(f,y-.045,.004); return smax(f,-(np.abs(z-.05)-.0008+0*x) if False else f,.001)
def hand(p,mode=0): # origen muñeca, dedos hacia -y; palma mira a -z ; pulgar hacia +x... (mano izq.)
    f=ell(p,(0,-.040,0),(.030,.036,.0165)); f=smin(f,cap(p,(0,.012,0),(0,-.015,0),.0185,.019),.012)
    cu=[.35,1.15,.5][mode]
    for i in range(4):
        x0=.0215-i*.0145; L=[.031,.034,.032,.025][i]; c=cu if mode!=2 or i>0 else .06; c=c if mode!=2 or i==0 else 1.35; r=.0085-.0006*i
        a=(x0,-.066+abs(i-1.3)*.003,0); P=[a]; ang=.18+c*.55
        for k,l in enumerate((L,L*.72,L*.55)): P.append((P[-1][0],P[-1][1]-l*np.cos(ang),P[-1][2]-l*np.sin(ang))); ang+=c
        f=smin(f,poly(p,P,[r*1.05,r,r*.95,r*.82],.004),.005)
    t=[(.022,-.022,-.004),(.040,-.042,-.012),(.046,-.066,-.018)] if mode==0 else [(.022,-.022,-.006),(.034,-.046,-.022),(.016,-.062,-.036)]
    return smin(f,poly(p,t,[.0125,.0105,.008],.006),.008)
def bow(p): m=mirror(p); f=ell(m,(.026,.0,.002),(.022,.016+.0,.009)); f=smax(f,-ell(m,(.030,0,.012),(.010,.004,.006)),.004); return smin(f,ell(p,(0,0,.004),(.0085,.009,.009)),.003)
def cravat(p): f=ell(p,(0,0,.002),(.015,.013,.010)); return smin(f,poly(p,[(0,-.012,.004),(0,-.055,.010),(0,-.10,.008)],[.010,.017,.008],.01),.006)
def shawlf(p): x,y,z=p; m=mirror(p); w=.004*np.sin(30*(y+.8*m[0])); f=smax(tors(p,.034)-w,-tors(p,.016),.004); f=smax(f,(.13-.25*m[0]-y)*.8,.012); f=smax(f,y-.415,.012); return smax(f,np.where(z>0,.012+.30*np.maximum(.33-y,0)-m[0],-1),.012)
def build(fn,lo,hi,d,n,ao=(.012,.03,.06),k=1.,col=None,morph=False):
    ax=[np.arange(lo[i],hi[i]+d,d,dtype=np.float32) for i in range(3)]; G=np.meshgrid(*ax,indexing='ij'); V=fn(G).astype(np.float32)
    v,f,_,_=marching_cubes(V,0,spacing=(d,)*3); v=v.astype(np.float32); f=f.astype(np.uint32)
    if len(f)>n: v,f=fs.simplify(v,f,target_count=n)
    c=(v/d).T; gr=[np.gradient(V,axis=i) for i in range(3)]; nn=np.stack([map_coordinates(g_,c,order=1,mode='nearest') for g_ in gr],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
    fn_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=f[:,::-1] if (fn_*nn[f[:,0]]).sum()<0 else f
    occ=0;W=0
    for s in ao: dd=map_coordinates(V,((v+nn*s)/d).T,order=1,mode='nearest'); w=1/(1+s/ao[0]*.35); occ=occ+w*np.clip((s-dd)/s,0,1); W+=w
    a=np.clip(1-1.1*occ/W,0,1); v=v+np.array(lo,np.float32); C=col(v,a) if col else np.repeat((.42+.66*a)[:,None],3,1); M=disp(v) if morph else {}
    return dict(v=v*k,n=nn,c=np.clip(C,0,1),f=np.ascontiguousarray(f),m={a_:b*k for a_,b in M.items()})
OUT={}
def put(n,o): OUT[n]=o
def save(fn):
    H={};B=b''
    for n,o in OUT.items():
        nv=len(o['v']); h=dict(nv=nv,nf=len(o['f']),o=len(B),m=list(o['m'])); B+=o['v'].astype('<f4').tobytes()+(o['n']*32767).astype('<i2').tobytes()+(o['c']*65535).astype('<u2').tobytes()+o['f'].astype('<u4').tobytes()
        for k in o['m']: B+=(o['m'][k]).astype('<f4').tobytes()
        B+=b'\0'*(-len(B)%4); H[n]=h
    j=json.dumps(H).encode(); j+=b' '*(-len(j)%4); open(fn,'wb').write(struct.pack('<I',len(j))+j+B); print(fn,len(B)//1024,'KB',{n:h['nf'] for n,h in H.items()})
FACES=dict(
 bart=dict(nose=1.12,hump=.5,brow=1.2,w=.97), labo=dict(age=.8,nose=1.05,nl=1.1,w=.95,jaw=.9), khed=dict(fat=.75,w=1.06,nose=1.15,lip=1.2), eiff=dict(age=.5,brow=1.25,nose=1.05,jaw=1.05), viol=dict(age=1,nose=1.15,nl=1.1,jaw=.9),
 pulz=dict(nose=1.25,hump=.9,nl=1.15,w=.9,jaw=.85,chin=.6), evar=dict(age=1,nose=1.4,nl=1.25,hump=.8,w=.86,jaw=.85,cheek=.7,neck=.85), clev=dict(fat=1.0,w=1.1,jaw=1.15,nose=1.05,neck=1.25), rich=dict(fat=.95,w=1.08,age=.4,nose=1.2,neck=1.2), sena=dict(fat=.6,age=.6,w=1.03,nose=1.2),
 m1=dict(), m2=dict(nose=1.15,jaw=1.1,brow=1.2), m3=dict(w=.95,nose=.95,lip=1.25,cheek=1.1), 
 f1=dict(w=.93,jaw=.80,nose=.78,brow=.45,lip=1.2,neck=.72,cheek=1.15,lipc=1.2), f2=dict(w=.92,jaw=.82,nose=.88,brow=.5,lip=1.3,neck=.72,lipc=1.1), moth=dict(age=1,w=.93,jaw=.9,nose=1.1,hump=.4,brow=.7,lip=.85,neck=.8,lipc=.5), gran=dict(age=1,w=1,jaw=.85,nose=1.05,brow=.5,fat=.35,neck=.8,lipc=.6),
 k1=dict(w=1.02,jaw=.72,nose=.62,nl=.8,brow=.3,lip=1.0,neck=.62,cheek=1.35,blush=1.5), k2=dict(w=1.0,jaw=.70,nose=.68,nl=.8,brow=.25,lip=1.25,neck=.62,cheek=1.3,blush=1.2))
if __name__=='__main__':
    hb=((-.56,-1.02,-.60),(.56,.68,.66)); d=.0135
    for n,q in FACES.items(): put('h_'+n,build(lambda p:headf(p,q),*hb,d,13000,(.03,.07,.14),K,lambda v,a:hcol(v,a,q),True))
    Hh=lambda fn,lo=(-.64,-1.0,-.80),hi=(.64,.84,.72),n=9000,m=False:build(fn,lo,hi,.0145,n,(.03,.07),K,None,m)
    put('r_man',Hh(hair_man)); put('r_side',Hh(hair_side)); put('r_boy',Hh(hair_boy)); put('r_bun',Hh(hair_bun)); put('r_wavy',Hh(lambda p:hair_man(p,.10,1.7,-.36)))
    lo,hi=(-.50,-1.05,-.2),(.50,.1,.72)
    put('b_full',Hh(lambda p:beard(p,.10),lo,hi,8000,True)); put('b_short',Hh(lambda p:beard(p,.0),lo,hi,7000,True)); put('b_long',Hh(lambda p:beard(p,.32),(-.5,-1.3,-.2),hi,9000,True)); put('b_goat',Hh(lambda p:ell(p,(0,-.52,.36),(.075,.17,.075))+.007*np.sin(70*p[0]+20*p[1]),lo,hi,2500,True))
    put('m_thin',Hh(lambda p:mous(p,.7,.0,.05),lo,hi,2500,True)); put('m_full',Hh(lambda p:mous(p,1.15,.02,.0),lo,hi,3000,True)); put('m_walrus',Hh(lambda p:mous(p,1.55,.06,-.02),lo,hi,3000,True)); put('m_curl',Hh(lambda p:mous(p,.95,.0,.10),lo,hi,3000,True))
    put('e_brow',Hh(lambda p:brows(p,1),(-.4,.05,.2),(.4,.36,.6),1800,True)); put('e_browf',Hh(lambda p:brows(p,.6),(-.4,.05,.2),(.4,.36,.6),1500,True)); put('e_browb',Hh(lambda p:brows(p,1.35),(-.4,.05,.2),(.4,.36,.6),2000,True)); put('x_burns',Hh(burns,(-.56,-.5,-.15),(.56,.2,.35),2500))
    B=lambda fn,lo,hi,n,d=.0062:build(fn,lo,hi,d,n)
    lo,hi=(-.30,-.46,-.26),(.30,.47,.28)
    for s,f in (('',0),('F',.9)):
        put('c_coat'+s,B(lambda p:coat(p,f),lo,hi,12000,.0052)); put('c_shirt'+s,B(lambda p:shirt(p,f),lo,hi,5000)); put('c_vest'+s,B(lambda p:vest(p,f),lo,hi,6000)); put('c_hips'+s,B(lambda p:hips(p,f),lo,hi,2500))
    put('c_work',B(tshirt,lo,hi,6000)); put('c_tunic',B(tunic,lo,hi,7000)); put('c_bodice',B(bodice,lo,hi,7000)); put('c_robe',B(robe,(-.3,-.5,-.26),(.3,.45,.26),7000)); put('c_shawl',B(shawlf,lo,hi,7000,.005)); put('c_skirt',B(skirt,(-.36,-.64,-.36),(.36,.10,.32),12000,.0085))
    L=lambda fn,lo,hi,n,d=.0045:build(fn,lo,hi,d,n)
    put('a_up',L(uparm,(-.08,-.26,-.08),(.08,.08,.08),2200)); put('a_fo',L(foarm,(-.07,-.19,-.07),(.07,.06,.07),2200)); put('a_cuff',L(cuff,(-.05,-.19,-.05),(.05,-.13,.05),700)); put('l_th',L(thigh,(-.10,-.35,-.10),(.10,.11,.10),2600)); put('l_sh',L(shin,(-.08,-.28,-.08),(.08,.07,.08),2400)); put('l_shoe',L(shoe,(-.07,-.06,-.08),(.07,.07,.16),2600,.0032))
    for i,n in enumerate(('open','fist','point')): put('d_'+n,L(lambda p:hand(p,i),(-.06,-.20,-.10),(.07,.04,.04),3200,.0026))
    put('t_bow',L(bow,(-.06,-.03,-.02),(.06,.03,.03),1500,.0022)); put('t_crav',L(cravat,(-.03,-.12,-.02),(.03,.03,.03),1500,.0025))
    # figurantes de multitud
    def T(p,x,y,z): return [p[0]-x,p[1]-y,p[2]-z]
    def qman(p):
        t=T(p,0,.62,0); f=smin(tors(t,.016)-.05*np.clip((.05-t[1])/.40,0,1),1e3,.001); f=smax(f,-(t[1]+.36),.01); m=[np.abs(p[0]),p[1],p[2]]; f=smin(f,poly(m,[(.068,.58,0),(.068,.31,0),(.068,.06,0)],[.07,.055,.045]),.01); return smin(f,poly(m,[(.068,.03,0),(.075,.03,.09)],[.042,.03]),.01)
    def qwom(p): t=T(p,0,.62,0); return smin(bodice(t),skirt(t),.02)
    def qhead(p): return headf(p,dict(FACES['m1']))
    cc=lambda y0,lo,hi:(lambda v,a:np.where((v[:,1]<y0)[:,None],lo,hi)*(.5+.55*a)[:,None])
    put('q_man',build(qman,(-.28,-.02,-.24),(.28,1.09,.24),.013,800,(.02,.05),1,cc(.27,.30,1.))); put('q_wom',build(qwom,(-.36,-.02,-.36),(.36,1.09,.32),.015,900,(.02,.05),1)); put('q_head',build(qhead,(-.56,-.80,-.60),(.56,.68,.66),.03,700,(.05,.1),K,lambda v,a:hcol(v,a,FACES['m1']))); put('q_hair',build(hair_man,(-.64,-1.0,-.8),(.64,.84,.72),.035,380,(.05,.1),K))
    put('q_arm',build(lambda p:smin(poly(p,[(0,0,0),(0,-.19,0),(0,-.35,.02)],[.052,.045,.037]),ell(p,(0,-.41,.02),(.022,.045,.030)),.01),(-.08,-.48,-.08),(.08,.08,.1),.012,260,(.02,.04),1))
    def phar(p):
        x,y,z=p; m=mirror(p); bxx=lambda c,h,r:np.sqrt(sum(np.maximum(np.abs(p[i]-c[i])-h[i]+r,0)**2 for i in range(3)))+np.minimum(np.maximum(np.maximum(np.abs(p[0]-c[0])-h[0]+r,np.abs(p[1]-c[1])-h[1]+r),np.abs(p[2]-c[2])-h[2]+r),0)-r
        f=bxx((0,1.55,-.55),(1.35,1.55,1.25),.08); f=smin(f,bxx((0,3.7,-1.55),(1.2,2.2,.28),.1),.05); f=smin(f,bxx((0,.12,.6),(1.5,.14,2.2),.05),.02)
        f=smin(f,cap(m,(.52,3.35,-.9),(.52,3.28,1.35),.52,.46),.08); f=smin(f,cap(m,(.52,3.1,1.35),(.52,.55,1.30),.42,.34),.10); f=smin(f,cap(m,(.52,.42,1.3),(.55,.36,2.1),.26,.20),.08)
        f=smin(f,poly(p,[(0,3.4,-.9),(0,4.4,-.9),(0,5.35,-.85)],[.72,.66,.92],.3),.2); f=smin(f,ell(m,(.62,5.55,-.85),(.62,.42,.46)),.2); f=smin(f,poly(m,[(1.10,5.45,-.85),(1.15,4.35,-.75),(.72,3.95,.75)],[.33,.29,.21],.1),.06); f=smin(f,ell(m,(.55,3.86,1.12),(.24,.10,.42)),.05)
        h=[(x)/1.62,(y-7.05)/1.62,(z+.72)/1.62]; q=dict(nose=.85,jaw=1.05,lip=1.3,brow=.8,w=1.02); hd=headf(h,q)*1.62; hd=smin(hd,ell(p,(.166*1.62,7.05+.07*1.62,-.72+.338*1.62),(.17,.13,.14)),.03); hd=smin(hd,ell(p,(-.166*1.62,7.05+.07*1.62,-.72+.338*1.62),(.17,.13,.14)),.03); hd=smin(hd,ell(p,(0,7.05-.262*1.62,-.72+.42*1.62),(.2,.045,.1)),.03); f=smin(f,hd,.05)
        ne=ell(p,(0,7.35,-.95),(.86,.86,.88)); lap=smax(np.abs(m[0]-.86-.10*(7.4-y))-.24,smax(np.abs(y-6.45)-1.0,np.abs(z+.75)-.26,.05),.05); st=.022*np.sin(22*y); ne=smax(smin(ne,lap,.12)-st,-ell(p,(0,6.98,-.10),(.68,.86,.72)),.03); f=smin(f,ne,.03); f=smin(f,cap(p,(0,6.1,-.05),(0,5.55,.0),.13,.18),.04); f=smin(f,poly(p,[(0,7.75,-.12),(0,8.0,.05),(0,8.15,-.0)],[.1,.12,.07],.05),.04)
        return f+.02*np.sin(3.1*x+2*y)*np.sin(2.3*y+z)
    put('x_phar',build(phar,(-1.7,-.1,-2.1),(1.7,8.6,2.9),.075,16000,(.1,.25,.5),1,None))
    save('people.bin')
