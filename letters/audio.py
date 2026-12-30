import json,numpy as np,soundfile as sf,sys
from functools import lru_cache
from scipy.signal import resample_poly,butter,sosfilt,oaconvolve
SR=48000;T=json.load(open('timing.json'));S=json.load(open('story.json'));END=T['end'];N=int(END*SR);F32=np.float32
R=np.random.default_rng(7);f=lambda m:440*2**((m-69)/12);tt=lambda d:np.arange(int(d*SR))/SR
mix=np.zeros((N,2),F32);bed=np.zeros((N,2),F32)
class Buf:
    def __init__(s,t0,t1,tail=2.5):s.t0=t0;s.n=int((t1-t0+tail)*SR);s.b=np.zeros((s.n,2),F32)
    def add(s,x,t,g=1,p=0):
        i=int((t-s.t0)*SR)
        if i>=s.n:return
        if i<0:x=x[-i:];i=0
        x=x[:s.n-i];a=(p+1)*np.pi/4;s.b[i:i+len(x),0]+=(x*g*np.cos(a)*1.2).astype(F32);s.b[i:i+len(x),1]+=(x*g*np.sin(a)*1.2).astype(F32)
def noise(d,lo,hi,seed=None):
    r=R if seed is None else np.random.default_rng(seed);return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),r.normal(size=int(d*SR)))
# ---------------- instruments
@lru_cache(4000)
def piano(m,d):
    t=tt(d+.6);F=f(m);y=np.zeros_like(t)
    for k in range(1,9):
        if F*k>9000:break
        y+=np.sin(2*np.pi*F*k*(1+.0004*k*k)*t+k)*np.exp(-t*(1.3+.8*k)*(F/300)**.35)/k**1.3
    return (y*np.minimum(1,t/.005)*np.where(t<d,1,np.exp(-(t-d)*9))*.3).astype(F32)
@lru_cache(2000)
def pizz(m):
    F=f(m);t=tt(.7);return (sum(np.sin(2*np.pi*F*k*t)*np.exp(-t*(7+4*k))/k**1.1 for k in(1,2,3,4,5))*np.minimum(1,t/.002)*.35).astype(F32)
@lru_cache(2000)
def bell(m,d=1.6):
    F=f(m);t=tt(d);return (sum(a*np.sin(2*np.pi*F*r*t)*np.exp(-t*q) for r,a,q in((1,1,3),(2.76,.35,6),(5.4,.15,11),(.5,.25,2.5)))*np.minimum(1,t/.003)*.25).astype(F32)
@lru_cache(2000)
def harp(m,d=2.0):
    F=f(m);t=tt(d);return (sum(np.sin(2*np.pi*F*k*t+k)*np.exp(-t*(2.2+1.6*k))/k**1.2 for k in(1,2,3,4))*np.minimum(1,t/.003)*.3).astype(F32)
@lru_cache(600)
def strings(m,d,bright=1):
    F=f(m);t=tt(d+.5);y=np.zeros_like(t)
    for j,dt in enumerate((-.004,-.0015,.002,.0045)):
        ph=2*np.pi*F*(1+dt)*t+.012*np.sin(2*np.pi*(5+.3*j)*t)*np.minimum(1,t/.6)*F/120+j*1.7
        for k in range(1,10):
            if F*k>6500:break
            y+=np.sin(ph*k+j*k)/k**(1.75-.25*bright)
    a=min(.28,d*.3);e=np.minimum(1,t/a)*np.where(t<d,1,np.exp(-(t-d)*8));return (y*e*.05).astype(F32)
@lru_cache(600)
def flute(m,d):
    F=f(m);t=tt(d+.15);v=1+.006*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.35);ph=2*np.pi*np.cumsum(F*v)/SR;y=np.sin(ph)+.28*np.sin(2*ph)+.09*np.sin(3*ph);e=np.minimum(1,t/.05)*np.where(t<d,1,np.exp(-(t-d)*22));return (y*e*.16).astype(F32)
def hat(v=1):t=tt(.05);return noise(.05,6000,13000)*np.exp(-t*80)*v*.18
def snap(v=1):t=tt(.11);return noise(.11,1200,4500)*np.exp(-t*45)*v*.28
def kick(v=1):t=tt(.22);return np.sin(2*np.pi*(95*t-120*t*t))*np.exp(-t*20)*v*.5
CH={'C':(48,60,64,67),'Am':(45,60,64,69),'F':(41,60,65,69),'G':(43,59,62,67),'G7':(43,59,62,65),'Dm':(50,62,65,69),'Em':(52,59,64,67),'E7':(52,59,62,68),'A7':(45,61,64,67),'D7':(50,60,62,66),'Fm':(53,60,65,68),'C7':(48,58,64,67),'Bdim':(47,59,62,65)}
# the love theme: (beat, note, beats) over 8 bars of 3/4 -> C Am F G  C Em F G
TH=[(0,76,2),(2,79,1),(3,81,2),(5,79,1),(6,77,1.5),(7.5,76,.5),(8,72,1),(9,74,3),(12,76,2),(14,79,1),(15,83,2),(17,81,1),(18,81,1),(19,79,1),(20,77,1),(21,79,3)]
THC=['C','Am','F','G','C','Em','F','G7']
def theme(B,t0,t1,bt=.62,v=1,tr=0,lead='strings',minor=False,full=True):
    t=t0;n=0
    while t<t1-.6*3*bt:
        r,*c=CH[THC[n%8] if not minor else ['Am','F','Dm','E7','Am','Em','Dm','E7'][n%8]]
        B.add(piano(r+tr,2.6*bt),t,.55*v,-.2)
        for k in range(6):B.add(harp([c[0],c[1],c[2],c[1]+12,c[2],c[1]][k]+tr),t+k*bt/2,.34*v,-.4+.14*k)
        if full:
            for m in c:B.add(strings(m-12+tr,3*bt,0),t,.55*v,.25)
            B.add(strings(r+tr,3*bt,0),t,.6*v,-.1)
        for b,m,d in TH:
            if n%8*3<=b<n%8*3+3:
                if minor:m={76:76,79:77,81:81,83:80,74:74,72:72,77:74}.get(m,m)
                x=t+(b-n%8*3)*bt
                if x<t1-.2:
                    if lead=='strings':B.add(strings(m+tr,d*bt,1),x,1.0*v,.1);B.add(piano(m+tr,d*bt),x,.28*v,.2)
                    elif lead=='flute':B.add(flute(m+tr,d*bt*.95),x,.75*v,.15)
                    elif lead=='bell':B.add(bell(m+12+tr,1.8),x,.55*v,.2)
                    else:B.add(piano(m+tr,d*bt),x,.8*v,.15)
        t+=3*bt;n+=1
MEL={'C':[(0,79,.5),(1,76,.5),(2,79,.5),(3,84,1),(6,83,.5),(7,81,.5)],'Am':[(0,81,.5),(1,76,.5),(2,81,.5),(3,84,1),(6,83,.5),(7,81,.5)],'F':[(0,77,.5),(1,81,.5),(2,84,.5),(3,81,1),(6,79,.5),(7,77,.5)],'G7':[(0,79,.5),(1,83,.5),(2,86,.5),(3,83,1),(5,81,.5),(6,79,1)],'Dm':[(0,77,.5),(1,74,.5),(2,77,.5),(3,81,1),(6,79,.5),(7,77,.5)],'A7':[(0,76,.5),(1,79,.5),(2,81,.5),(3,85,1),(6,81,.5),(7,79,.5)],'D7':[(0,78,.5),(1,81,.5),(2,84,.5),(3,81,1),(6,78,.5),(7,76,.5)],'E7':[(0,76,.5),(1,80,.5),(2,83,.5),(3,80,1),(6,76,.5),(7,74,.5)]}
def cute(B,t0,t1,bpm=112,v=1,pr=('C','Am','F','G7','C','A7','D7','G7'),lead='piano'):
    b=60/bpm;t=t0;n=0
    while t<t1-b:
        ch=pr[n%len(pr)];r,*c=CH[ch]
        for k,q in enumerate([r,r+7 if r<47 else r-5]):B.add(pizz(q),t+2*k*b,.75*v,-.15);B.add(piano(q,.3),t+2*k*b,.3*v,-.15)
        for k in(1,3):
            for q in c:B.add(pizz(q),t+k*b,.32*v,.2)
            B.add(snap(.45*v),t+k*b,.45,.1)
        for k in range(8):B.add(hat(.36*v*(1 if k%2 else .55)),t+k*b/2,.3,.35)
        if ch in MEL and n%4!=3:
            for s,m,d in MEL[ch]:
                if n%8>=4:m+=12 if lead=='bell' else 0
                B.add({'piano':piano(m,d*b),'flute':flute(m,d*b*.85),'bell':bell(m,1.0)}[lead],t+s*b/2,(.5 if lead!='flute' else .38)*v,.22)
        t+=4*b;n+=1
def sneak(B,t0,t1,bpm=104,v=1,pr=('Am','Am','Dm','E7')):
    b=60/bpm;t=t0;n=0
    while t<t1-b:
        r,*c=CH[pr[n%len(pr)]];r=r if r<48 else r-12
        for k,m in enumerate([r,c[0]-12,c[1]-12,c[0]-12,r+1,c[0]-12,c[1]-12,c[2]-12]):B.add(pizz(m+12*(k%2)),t+k*b/2,.75*v,(-1)**k*.25)
        for k in(1,3):B.add(snap(.3*v),t+k*b,.35,.2)
        if n%2:
            for s,m in((0,81),(1,80),(2,81),(5,76)):B.add(flute(m-12,.16),t+s*b/2,.4*v,.3)
        t+=4*b;n+=1
def waltz(B,t0,t1,bpm=168,v=1):
    b=60/bpm;t=t0;n=0;pr=['C','C','G7','G7','G7','G7','C','C','F','F','C','A7','D7','G7','C','C']
    ml=[(0,76,2),(2,79,1),(3,84,3),(6,83,2),(8,81,1),(9,79,3),(12,77,2),(14,81,1),(15,86,3),(18,84,2),(20,81,1),(21,79,3),(24,81,2),(26,84,1),(27,89,3),(30,88,2),(32,84,1),(33,81,3),(36,78,1),(37,81,1),(38,84,1),(39,83,1),(40,81,1),(41,79,1),(42,84,5)]
    while t<t1-b:
        r,*c=CH[pr[n%16]];B.add(strings(r if r>44 else r+12,b*1.1,0),t,.8*v,-.2);B.add(pizz(r),t,.7*v,-.1)
        for k in(1,2):
            for m in c:B.add(strings(m,b*.45,0),t+k*b,.5*v,.2)
        for q,m,d in ml:
            if n%16*3<=q<n%16*3+3:B.add(strings(m,d*b,1),t+(q-n%16*3)*b,.95*v,.1);B.add(flute(m,d*b*.9),t+(q-n%16*3)*b,.25*v,.3)
        t+=3*b;n+=1
def tense(B,t0,t1,bpm=126,v=1):
    b=60/bpm;t=t0;n=0;pr=['Am','F','Dm','E7']
    while t<t1-b:
        r,*c=CH[pr[n%4]];r=r if r<48 else r-12
        for k in range(8):B.add(strings(r+12*(k%2),b*.36,1),t+k*b/2,.75*v,-.1);B.add(pizz(r+12),t+k*b/2,.35*v,.1)
        for m in c:B.add(strings(m,4*b,0),t,.4*v,.3)
        for k in(0,2):B.add(kick(.8*v),t+k*b,.6)
        if n%2:
            for s,m in((0,76),(2,77),(4,76),(6,72)):B.add(strings(m,b*.9,1),t+s*b/2,.6*v,.2)
        t+=4*b;n+=1
def chase(B,t0,t1,bpm=152,v=1):
    b=60/bpm;t=t0;n=0;pr=['C','C','F','G7','Am','D7','G7','G7']
    while t<t1-b:
        ch=pr[n%8];r,*c=CH[ch]
        for k in range(4):B.add(pizz([r,c[0]-12,r+7 if r<47 else r-5,c[1]-12][k]),t+k*b,.8*v,-.15)
        for k in(1,3):
            for m in c:B.add(piano(m,.1),t+k*b,.3*v,.2)
            B.add(snap(.6*v),t+k*b,.5,.1)
        for k in(0,2):B.add(kick(.8*v),t+k*b,.6)
        for k in range(8):B.add(hat(.45*v),t+k*b/2,.3,.35)
        sc=[c[0]+12,c[1]+12,c[2]+12,c[1]+12,c[2]+12,c[0]+24,c[2]+12,c[1]+12]
        for k,m in enumerate(sc):B.add(strings(m,b*.32,1),t+k*b/2,.6*v,.15)
        t+=4*b;n+=1
def dream(B,t0,t1,bt=.5,v=1,pr=('F','C','Dm','Am')):
    t=t0;n=0
    while t<t1-bt:
        r,*c=CH[pr[n%len(pr)]]
        for k in range(8):B.add(bell([c[0],c[1],c[2],c[1]+12][k%4]+12,1.8),t+k*bt,.3*v,-.5+.14*k)
        for m in c:B.add(strings(m-12,8*bt,0),t,.5*v,.2)
        B.add(piano(r,3),t,.5*v,-.1);t+=8*bt;n+=1
def riser(B,t,d=1.0,v=1):x=tt(d);B.add(noise(d,400,5000)*(x/d)**2.2*.35*v,t,.6)
# ---------------- effects
def whoosh(d=.4):x=tt(d);return noise(d,300,3500)*np.sin(np.pi*x/d)**2*.5
def thud(v=1):x=tt(.16);return (np.sin(2*np.pi*(150-330*x)*x)*np.exp(-x*26)+noise(.16,300,2000)*np.exp(-x*60)*.4)*v*.5
def pop(m=72):x=tt(.1);return np.sin(2*np.pi*f(m)*(1+3*x)*x)*np.exp(-x*32)*.4
def step(v=1):x=tt(.07);return noise(.07,250,1800)*np.exp(-x*70)*v*.4
def sting(B,t,up=True):
    for k,m in enumerate((72,75,78,81)):B.add(strings(m,.5,1),t,.5,-.3+.2*k)
def sparkle(B,t,n=8,v=1):
    for k in range(n):B.add(bell(88+[0,3,7,10,12,15,19,22,24,27][k%10],.9),t+k*.055,.22*v,-.6+1.2*R.random())
def crowd(d,v=1,seed=1):
    r=np.random.default_rng(seed);y=np.zeros(int(d*SR))
    for lo,hi,a in((180,420,1),(500,1100,.7),(1300,2600,.25)):
        n=noise(d,lo,hi,seed);e=np.interp(np.arange(len(n)),np.linspace(0,len(n),int(d*3)+4),.5+.5*r.random(int(d*3)+4));y+=n*e*a
    return y*.09*v
def sea(d,seed=2):
    x=tt(d);n=noise(d,150,1600,seed);return n*(.35+.65*(.5+.5*np.sin(2*np.pi*x/6.3+np.sin(x*.31)))**2)*.13
def birds(B,t0,t1,v=1):
    t=t0+R.random()
    while t<t1:
        b=2600+1400*R.random()
        for k in range(R.integers(2,6)):x=tt(.09);B.add(np.sin(2*np.pi*(b*x+3500*x*x*(1 if R.random()>.5 else -1)))*np.sin(np.pi*x/.09)*.05*v,t+k*.12,.5,R.random()*1.6-.8)
        t+=1.6+3.4*R.random()
def gull(B,t):
    for k in range(3):x=tt(.32);F=1150-420*x/.32+160*np.sin(np.pi*x/.32);ph=2*np.pi*np.cumsum(F)/SR;B.add((np.sin(ph)+.5*np.sin(2*ph))*np.sin(np.pi*x/.32)**.7*.05,t+k*.36,.5,.5)
def cricket(B,t0,t1):
    t=t0
    while t<t1:
        for k in range(4):x=tt(.045);B.add(np.sin(2*np.pi*4300*x)*np.sin(np.pi*x/.045)*.018,t+k*.065,.5,.6)
        t+=.75+.5*R.random()
def engine(d):
    x=tt(d);F=26+2*np.sin(x*1.3)+1.2*np.sin(x*5.1);ph=2*np.pi*np.cumsum(F)/SR;p=np.maximum(0,np.sin(ph))**6;return (sosfilt(butter(2,[70,900],'band',fs=SR,output='sos'),p*R.normal(size=len(x)))*.5+np.sin(ph*2)*.12*p)*.45+noise(d,200,900)*.03
def bang(kind,B,t):
    if kind=='crash':B.add(thud(1.2),t,.8);[B.add(pop(60+k*3),t+.05+k*.05,.35,(-1)**k*.4) for k in range(4)];x=tt(1.4);B.add(noise(1.4,2500,9000)*np.exp(-x*2.6)*(.4+.6*np.sin(x*50)**2)*.16,t+.1,.7)
    if kind=='door':B.add(thud(1.6),t,1);B.add(noise(.3,100,900)*np.exp(-tt(.3)*14)*.6,t,.8);B.add(thud(1.2),t+.75,.7);B.add(thud(1.6),t+2.0,1)
    if kind=='press':
        for k in range(6):B.add(thud(.8),t+k*.55,.4,-.4);B.add(noise(.12,800,3000)*np.exp(-tt(.12)*30)*.25,t+.2+k*.55,.4,-.4)
    if kind=='bump':B.add(thud(1.5),t,1);B.add(thud(1.0),t+.14,.7);[B.add(pop(58+j*4),t+.1+j*.06,.25,(-1)**j*.5) for j in range(3)]
    if kind=='slam':B.add(thud(2.0),t,1);B.add(noise(.35,90,800)*np.exp(-tt(.35)*13)*.8,t,.9);B.add(bell(91,.8),t+.05,.22,.4)
    if kind=='gasp':x=tt(.55);[B.add(noise(.55,600+200*k,2600+300*k,k+5)*np.sin(np.pi*x/.55)**1.5*.3,t+.03*k,.5,-.6+.3*k) for k in range(5)]
    if kind=='honk':
        for k in range(3):x=tt(.22);ph=2*np.pi*np.cumsum(390-110*x/.22+25*np.sin(x*150))/SR;B.add((np.sign(np.sin(ph))*.4+np.sin(2*ph)*.4)*np.sin(np.pi*x/.22)**.5*.22,t+k*.3,.6,.4)
        x=tt(.5);ph=2*np.pi*230*x;B.add((np.sin(ph)+.6*np.sin(2*ph)+.5*np.sin(3*ph))*np.minimum(1,x/.03)*np.minimum(1,(.5-x)/.05)*.16,t-.6,.6)
    if kind=='tick':
        for k in range(4):x=tt(.05);B.add((np.sin(2*np.pi*2300*x)+.5*noise(.05,2000,6000))*np.exp(-x*110)*.5,t+k*.5,.6)
    if kind=='whistle':
        x=tt(1.7);v=np.minimum(1,x/.12)*np.minimum(1,(1.7-x)/.35);y=sum(np.sin(2*np.pi*q*x*(1+.002*np.sin(9*x)))for q in(523,622,740,880))*.07+noise(1.7,1200,4500)*.05;B.add(y*v,t,.9,-.3)
    if kind=='train':
        k=0;q=t;g=.62
        while k<26 and g>0:
            x=tt(.2);B.add(noise(.2,150,1700)*np.exp(-x*17)*.7*max(0,1-k/30),q,.6,-.2-.02*k);q+=g;g=max(.17,g*.9);k+=1
        bang('whistle',B,t+.2)
ir=(R.normal(size=(int(1.1*SR),2))*np.exp(-tt(1.1)*5)[:,None]*.011).astype(F32)
def rev(b,a):return b+a*np.stack([oaconvolve(b[:,c],ir[:,c])[:len(b)] for c in(0,1)],1).astype(F32)
# ---------------- per scene
SC=T['scenes']+[END]
shots=T['shots'];st=S['shots']
def lineT(txt):
    for l in T['lines']:
        if txt in l['t']:return l
for i,sc in enumerate(S['scenes']):
    t0,t1=SC[i],SC[i+1];M=Buf(t0,t1,1.2);X=Buf(t0,t1,2.0);mu=sc['music'];se=sc['set'];li=sc['light'];e=t1-.35
    z=[l for l in T['lines'] if t0<=l['s']<t1]
    def L(q):
        r=[l for l in z if l['t'].startswith(q)]
        if not r:raise SystemExit(f'falta: {i} {q}')
        return r[0]['s']
    if mu=='hook':chase(M,t0+.1,e,144,.85)
    elif mu=='title':theme(M,t0,t1+.6,.55,1.15,0,'strings');X.add(sea(t1-t0+1),t0,.8)
    elif i==3:cute(M,t0+.3,L('My dearest')-.3,108,.8);theme(M,L('My dearest'),L('And that is really')-.3,.72,.8,0,'flute');cute(M,L('And that is really'),e,108,.8,lead='flute')
    elif i==4:cute(M,t0+.3,L('I loved your last')-.3,108,.85,lead='bell');theme(M,L('I loved your last'),L('A man who writes')-.3,.74,.6,0,'piano');sneak(M,L('A man who writes'),L('So. Marriage')-.4,100,.7);theme(M,L('May I ask'),L('Yes! She said')-.3,.78,.65,0,'piano');cute(M,L('Yes! She said'),e,120,.9)
    elif i==5:cute(M,t0+.3,L('You haven')-.3,96,.6,('F','C','G7','C'),'flute');theme(M,L('You haven'),L('Late for lunch')-.2,.78,.75,0,'piano');cute(M,L('Late for lunch'),e,104,.6,lead='flute')
    elif mu=='waltz':
        q=L('Pardon me');b=L('It was a very');c=L("That's the laugh");d=L('Menus! Enjoy');waltz(M,t0+.2,q,168,.8);sneak(M,q+.1,b-.3,104,.75);waltz(M,b,c-.3,150,.6);theme(M,c,L("You're shaking")-.2,.72,.75,0,'piano');theme(M,L("You're shaking"),d-.2,.72,.8,0,'strings');sneak(M,d,e,112,.85)
    elif mu=='sneak':sneak(M,t0+.3,e,104,.95)
    elif mu=='heist':
        q=L('Mm. Lovely');sneak(M,t0+.2,q,120,1.05,('Am','Dm','Am','E7'));riser(X,q,1.2,.7);sneak(M,L('What? Is'),e,96,.75)
    elif i==10:theme(M,t0+.4,L('Feel this')-.3,.78,.7,0,'piano',True);sneak(M,L('Feel this'),L("It's all right")-.4,96,.7);dream(M,L("It's all right"),L('Get my coat')-.3,.5,.7);cute(M,L('Get my coat'),e,118,.8)
    elif mu=='walk':cute(M,t0+.2,e,120,1.0,('C','G7','Am','F'),'flute')
    elif i==12:
        cute(M,t0+.2,L("What's this")-.4,96,.55,('F','C','G7','C'),'flute');theme(M,L('Butter. Eggs'),L('The sea keeps')-.4,.72,.5,0,'bell',False,False);theme(M,L('The sea keeps'),L('He paid me')-.2,.72,.8,0,'piano');theme(M,L('After that'),L('You lied')-.2,.74,.7,0,'piano');theme(M,L('You wrote about')+3,L('I said yes to him')-.3,.7,.95,0,'strings');theme(M,L('I said yes to him'),L('You are a terrible')-.2,.78,.8,0,'piano',True);cute(M,L('You are a terrible'),e,104,.7,('F','C','G7','C'),'bell')
    elif i==13:cute(M,t0+.3,L('My dearest')-.3,100,.85);theme(M,L('My dearest'),L('Put my hotels')-.2,.7,.75,0,'flute');sneak(M,L('Put my hotels'),e,96,.7)
    elif mu=='dream':dream(M,t0+.3,e,.48,.9)
    elif i==15:cute(M,t0+.2,L('Do you love him')-.3,104,.6,('F','C','G7','C'),'flute');theme(M,L('Do you love him'),L('A ferry coat')-.4,.8,.7,0,'piano',True);sneak(M,L('A ferry coat')-.2,e+.4,96,1.0)
    elif i==16:
        n=L("There's a seagull");c=L("I can't");g=L('Well, well');dream(M,t0+.2,L('Violet. This one')-.4,.56,.6,('F','C','Dm','Am','F','C','G','C'));theme(M,L('Violet. This one'),L('Which one is')-.3,.7,.8,0,'piano');theme(M,L("There's no music")-.2,n+3,.8,.35,0,'bell',False,False);theme(M,n+3.2,c-.3,.52,1.2,0,'strings');theme(M,c+.2,g-.5,.8,.75,0,'piano',True);sneak(M,g-.3,e,100,.95)
    elif i==18:tense(M,t0+.1,L("She isn't for sale")-.3,112,.6);theme(M,L("She isn't for sale"),L('Saturday, Mr')-.3,.86,.75,0,'piano',True);sneak(M,L('Saturday, Mr'),e+.3,92,.8)
    elif i==20:theme(M,t0+.4,L('Her mother told')-.2,.86,.7,0,'piano',True);theme(M,L("You'll do no such"),e,.76,.8,0,'strings')
    elif i==23:theme(M,t0+.3,L('Now blow')-.4,.8,.85,0,'strings');sneak(M,L('Now blow'),L("He didn't take")-.4,100,.7);theme(M,L("He didn't take")-.1,L('Then skip it')-.2,.68,.9,0,'strings');cute(M,L('Then skip it'),e,116,.8,('C','F','G7','C'),'piano')
    elif i==24:cute(M,t0+.2,L('Hold still')-.4,112,.7,('C','F','G7','C'),'flute');theme(M,L('Hold still'),t1+.3,.8,.8,0,'piano',True)
    elif mu=='tender' and se=='station':theme(M,t0,t1+.5,.62,.8,0,'flute')
    elif mu=='tender':theme(M,t0+.4,e,.76,.7,0,'piano')
    elif mu=='love' and li=='memory':theme(M,t0+.1,t1+.3,.5,.85,0,'flute')
    elif i==33:theme(M,t0+.2,L('For fifty years')-.3,.76,.75,0,'piano');theme(M,L('For fifty years'),t1-.4,.64,1.05,0,'strings')
    elif mu=='sad':theme(M,t0+.4,e,.84,.75,0,'piano',True)
    elif mu=='chase':chase(M,t0+.1,e,156,.95)
    elif mu=='wedding':
        theme(M,t0+.3,L('Excuse me')-.4,.5,.85,0,'strings');sneak(M,L('Excuse me'),L('Try the one')-.2,100,.75);sneak(M,L('The sea is'),L("You didn't write")-.3,92,.6,('Am','E7'));tense(M,L('I paid for'),L('Here. Keep')-1.2,132,.75);theme(M,L('Here. Keep'),L('Violet. Wait')-.3,.66,.7,0,'flute');theme(M,L('Violet. Wait'),L('What time')-.2,.72,.95,0,'strings',True);riser(X,L('What time'),1.6,.6);chase(M,L('Six fifteen!')-.05,e,152,1.05)
    elif i==27:tense(M,t0+.1,L('Son? Are')-.4,120,.7);theme(M,L('Son? Are'),L('I can give')-.3,.8,.7,0,'piano');tense(M,L('I can give'),e,126,.8)
    elif i==29:
        tense(M,t0,L("I'm sorry, son")-.2,138,.9);theme(M,L("I'm sorry, son"),L('Jack! Jack!')-1.2,.8,.7,0,'piano',True);chase(M,L('Jack! Jack!')-1.0,L('Wait! Please')+1.8,156,.8);theme(M,L('No. No, no'),L("You're late")-1.5,.9,.6,0,'piano',True,False);theme(M,L('I had one foot'),L('The next one is')-.2,.72,.8,0,'piano');cute(M,L('The next one is'),L('Say something')-.6,100,.5,('F','C','G7','C'),'flute');q=L('I love you');theme(M,L('Say something'),q-.4,.8,.5,0,'bell',False,False);theme(M,q+.3,t1+.4,.56,1.35,0,'strings')
    elif mu=='cute':cute(M,t0+.3,e,108 if se!='shop' else 112,.9,lead=['piano','flute','bell'][i%3])
    else:raise SystemExit(f'sin musica {i} {mu}')
    if se=='pier' and mu!='title':X.add(sea(t1-t0+1.5,i),t0,.75);[gull(X,q) for q in np.arange(t0+2,t1,13.0)]
    # ambience
    if se in('garden','wedding','street','porch') and li!='night':birds(X,t0,t1,.9)
    if se=='wedding':X.add(crowd(t1-t0,.4,i),t0,.5)
    if se=='ballroom':X.add(crowd(t1-t0,.9,i),t0,.6)
    if se=='street':X.add(crowd(t1-t0,.6,i),t0,.5)
    if se=='station':X.add(crowd(t1-t0,.45,i)+noise(t1-t0,500,2500,i)*.012,t0,.5)
    if se=='road':X.add(engine(t1-t0),t0,.55)
    if li in('night','lamp') and se in('bedroom','parlor'):cricket(X,t0,t1)
    if se=='shop' and li!='memory':
        for q in np.arange(t0+.5,t1,1.0):x=tt(.03);X.add(np.sin(2*np.pi*1700*x)*np.exp(-x*160)*.05,q,.4,.6)
    # shot driven sounds
    for k,h in enumerate(st):
        if h['sc']!=i:continue
        s,e2=shots[k]['s'],shots[k]['e'];o=h['o']
        if o.get('tr')=='whip':X.add(whoosh(.36),s-.12,.55)
        if o.get('tr') in('white','dis'):[X.add(harp(m),s-.1+j*.05,.3,-.5+.12*j) for j,m in enumerate((60,64,67,72,76,79,84,88))]
        if 'vert' in o:riser(X,s,min(1.1,e2-s),.45);X.add(strings(57,min(1.4,e2-s),1),s,.4);X.add(strings(63,min(1.4,e2-s),1),s,.4)
        if h['cam']=='ecu':X.add(bell(98,.7),s+.12,.3)
        for a in h['at']+[q['o'] for q in h['items'] if q['k']=='ev']:
            if a.get('to') and se not in('road',):
                g=a.get('gait');dt=.21 if g=='run' else .62 if g=='slow' else .42
                for q in np.arange(s+.1,e2,dt):X.add(step(1.0 if g=='run' else .6),q,.35,R.random()*.5-.25)
            p=a.get('prop') or ''
            if p in('letter','twelve','list','sam','note','envelope','bank','seven','check','newspaper'):X.add(noise(.22,2500,8000)*np.sin(np.pi*tt(.22)/.22)*.12,s+.15,.4)
        for q in h['items']:
            if q['k']!='fx':continue
            if q['n']=='hearts':[X.add(pop(74+j*4),q['s']+j*.2,.3) for j in range(3)];sparkle(X,q['s'],5,.6)
            if q['n']=='stars':sparkle(X,q['s'],9,.9)
            if q['n']=='papers':X.add(noise(1.6,1500,7000)*np.exp(-tt(1.6)*2)*(.5+.5*np.sin(tt(1.6)*40))*.22,q['s'],.6)
            if q['n']=='steam':X.add(noise(2.2,1500,8000)*np.exp(-tt(2.2)*1.8)*.12,q['s'],.6,-.3)
            if q['n']=='title':sparkle(X,q['s']+.2,10,.8)
    for q in T['sfx']:
        if t0<=q['t']<t1:bang(q['n'],X,q['t'])
    M.b=rev(M.b,.9);X.b=rev(X.b,.6);rms=np.sqrt(np.mean(M.b**2)+1e-9);M.b*=.062/max(rms,.02)
    # voices of this scene and ducking
    n=M.n;act=np.zeros(max(n,X.n),F32);V=np.zeros((max(n,X.n),2),F32)
    PAN={'N':0,'V':-.06,'J':.07,'T':.08,'M':.05,'G':.06,'C':-.08,'R':.08,'P':0,'K':.12,'S':.05};LV={'N':1.0,'G':1.06,'J':1.08,'T':1.04,'S':1.08}
    for l in T['lines']:
        if not(t0<=l['s']<t1):continue
        a,sr=sf.read(f"voice/{l['f']}.wav");a=resample_poly(a,2,1);a=sosfilt(butter(2,80,'high',fs=SR,output='sos'),a);r=np.sqrt(np.mean(a[np.abs(a)>.03]**2));a=np.tanh(a*(.17/r)*1.12)*LV.get(l['w'],1.03);j=int((l['s']-t0)*SR);a=a[:len(V)-j];p=(PAN.get(l['w'],0)+1)*np.pi/4;V[j:j+len(a),0]+=(a*np.cos(p)*1.414).astype(F32);V[j:j+len(a),1]+=(a*np.sin(p)*1.414).astype(F32);act[max(0,j-int(.12*SR)):j+len(a)+int(.14*SR)]=1
    w=int(.18*SR);h=np.hanning(w).astype(F32);d=oaconvolve(act,h/h.sum(),'same');i0=int(t0*SR)
    def put(dst,b,g):
        k=min(len(b),N-i0);dst[i0:i0+k]+=(b[:k]*(g[:k,None] if g is not None else 1)).astype(F32)
    put(mix,M.b,1-.6*d[:len(M.b)]);put(mix,X.b*.72,1-.42*d[:len(X.b)]);put(mix,V,None);put(bed,M.b,None);put(bed,X.b*.72,None)
    print(i,se,mu,round(t0,1),round(t1-t0,1),flush=True)
fd=int(1.6*SR)
for b in(mix,bed):b[-fd:]*=np.linspace(1,0,fd)[:,None].astype(F32)
for n,b in(('mix_raw.wav',mix),('bed_raw.wav',bed)):
    np.tanh(b*.95,out=b);b*=.97/.95;sf.write(n,b,SR,subtype='PCM_24')
