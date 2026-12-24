import numpy as np, soundfile as sf, scipy.signal as ss
SR=44100; rs=np.random.default_rng(4)
tt=lambda d:np.arange(int(d*SR))/SR; m=lambda n:440*2**((n-69)/12)
def F(a,i=.004,o=.03):
    a=np.array(a,'f8'); n=min(len(a)//2,int(i*SR));k=min(len(a)//2,int(o*SR)); a[:n]*=np.linspace(0,1,n) if n else 1; a[-k:]*=np.linspace(1,0,k); return a
def bp(x,lo,hi): return ss.sosfilt(ss.butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f): return ss.sosfilt(ss.butter(2,f,'low',fs=SR,output='sos'),x)
def hp(x,f): return ss.sosfilt(ss.butter(2,f,'high',fs=SR,output='sos'),x)
nz=lambda d:rs.normal(size=int(d*SR)); sw=lambda f:2*np.pi*np.cumsum(f)/SR
def glide(a,b,d): t=tt(d); return np.sin(sw(np.geomspace(a,b,len(t))))
def bell(f,d=.9): t=tt(d); return F(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k,a,q in [(1,1,4),(2.76,.4,7),(5.4,.18,12)]))*.6
def thud(f=60,d=.45): t=tt(d); return F(np.sin(sw(f+f*1.6*np.exp(-t*28)))*np.exp(-t*10)+lp(nz(d),600)*np.exp(-t*28)*1.6)
def whoosh(d=.45,lo=250,hi=3000): t=tt(d); n=nz(d); return F(sum(bp(n,f,f*1.6)*np.exp(-((t/d-k)/.22)**2) for k,f in zip(np.linspace(.15,.85,6),np.geomspace(lo,hi,6)))*np.sin(np.pi*t/d))*.9
def clang(d=.8): t=tt(d); return F(sum(np.sin(2*np.pi*f*t+f)*np.exp(-t*k) for f,k in [(310,7),(497,8),(811,10),(1330,13),(2110,17)])*.35+bp(nz(d),1200,6000)*np.exp(-t*28)*.6)
def creak(d=.5,f=190): t=tt(d); return F(bp(ss.sawtooth(sw(f*(1+.4*np.sin(2*np.pi*1.3*t))))*(.6+.4*np.sign(np.sin(2*np.pi*29*t))),400,2400)*np.sin(np.pi*t/d))*.6
def cheer(d=2.6): t=tt(d); n=nz(d); a=bp(n,500,2600)*(1+.5*np.sin(2*np.pi*5.3*t))+.6*bp(n,900,1500)*(1+np.sin(2*np.pi*7.1*t+1)); return F(a*np.minimum(1,t/.25)*np.exp(-t*.9),.05,.5)*1.1
def boom(d=2.6): t=tt(d); return F(np.sin(sw(38+70*np.exp(-t*9)))*np.exp(-t*2.2)*1.3+lp(nz(d),380)*np.exp(-t*2.4)*3+lp(nz(d),2500)*np.exp(-t*9)*1.2)
def horn(f=110,d=1.3): t=tt(d); return F(lp(ss.sawtooth(2*np.pi*f*t)+ss.sawtooth(2*np.pi*f*1.503*t)*.7,900)*np.minimum(1,t/.12),.05,.25)*.45
def brass(f,d): t=tt(d); return F(lp(ss.sawtooth(2*np.pi*f*t)+ss.sawtooth(2*np.pi*f*1.004*t),1700)*np.minimum(1,t/.05),.02,.08)*.35
def seq(L): 
    n=int(max(s*SR+len(a) for s,a in L)); b=np.zeros(n+1)
    for s,a in L: i=int(s*SR); b[i:i+len(a)]+=a
    return b
def noiseloop(d,lo,hi,mod): t=tt(d); return F(bp(nz(d),lo,hi)*mod(t),.15,.4)
def step(f=1300): t=tt(.08); return F(lp(nz(.08),f)*np.exp(-t*55)*1.5)
def knock(f=420): t=tt(.13); return F((np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*2.3*t))*np.exp(-t*45)+bp(nz(.13),900,3800)*np.exp(-t*90)*.9)
def pop(f=520): t=tt(.11); return F(np.sin(sw(f+f*1.5*t/.11))*np.exp(-t*24))
def gull():
    out=[]
    for s,d,f in ((0,.28,1500),(.34,.2,1700),(.58,.34,1450)): t=tt(d); q=np.sin(sw(f*(1+.35*np.sin(np.pi*t/d)))); out.append((s,F(bp(q+.4*np.sign(q),900,5000)*np.sin(np.pi*t/d)**.6)*.5))
    return seq(out)
S={'pop':lambda:pop(480+rs.integers(0,120)),'hit':lambda:thud(85,.3)*.8+np.pad(whoosh(.2),(0,int(.3*SR)-int(.2*SR)))*.4,'type':lambda:seq([(i*.045,knock(1500)*.3) for i in range(9)]),'count':lambda:seq([(i*.05,F(np.sin(2*np.pi*(900+i*22)*tt(.03)),.002,.01)*.25) for i in range(20)]),'coins':lambda:seq([(i*.055+rs.random()*.03,bell(2300+rs.integers(0,1500),.22)*.35) for i in range(12)]),
'thud':lambda:thud(),'boom':boom,'thunder':lambda:boom(3.2)*.8+F(lp(nz(3.2),220)*(1+np.sin(2*np.pi*3*tt(3.2)))*np.exp(-tt(3.2)*1.1)*1.5),'whoosh':whoosh,'clink':lambda:seq([(0,bell(2600,.5)*.6),(.03,bell(3300,.5)*.4)]),'stinger':lambda:seq([(0,brass(m(45),.9)),(0,brass(m(51),.9)),(0,thud(50,.6))]),'magic':lambda:seq([(i*.05,bell(m(76+[0,4,7,12,16,19][i]),.7)*.35) for i in range(6)]),'ding':lambda:bell(1318,.8)*.8,
'sadtrombone':lambda:seq([(i*.3,brass(m(58-i),.29 if i<3 else .9)*(1 if i<3 else 1)) for i in range(4)]),'paper':lambda:F(hp(nz(.3),2500)*np.abs(np.sin(2*np.pi*9*tt(.3)))*.5),'clang':clang,'scrape':lambda:creak(.7,120),'poof':lambda:whoosh(.3,150,900)+0,'angel':lambda:seq([(i*.09,bell(m([60,64,67,72,76,79][i]),1.8)*.3) for i in range(6)]+[(0,F(sum(np.sin(2*np.pi*m(n)*tt(2)) for n in (60,64,67,72))*.09,.4,.8))]),'boomlow':lambda:thud(42,.9)*1.3,
'hammer':lambda:seq([(i*.24+rs.random()*.05,knock(330+rs.integers(0,300))*.55+np.pad(bell(1400+rs.integers(0,500),.12)*.18,(0,0))[:len(knock())] if 0 else knock(330+rs.integers(0,300))*.6) for i in range(12)]),'saw':lambda:seq([(i*.24,F(bp(nz(.2),700,3600)*np.sin(np.pi*tt(.2)/.2))*.5) for i in range(6)]),'tick':lambda:knock(1900)*.5,'creak':creak,'slide':lambda:F(glide(1400,220,1.0)*.5,.02,.1),'steam':lambda:F(hp(nz(2.2),3000)*.25,.3,.9),'steps':lambda:seq([(i*.36,step()) for i in range(7)]),'spring':lambda:F(np.sin(sw(260+140*np.sin(2*np.pi*13*tt(.7))*np.exp(-tt(.7)*4)))*np.exp(-tt(.7)*5)*.6),'stamp':lambda:thud(75,.35)*1.2+0,'tinyding':lambda:bell(2093,.6)*.5,
'train':lambda:seq([(i*.42,seq([(0,step(700)*1.2),(.1,step(700)*.9)])) for i in range(9)]+[(.5,horn(330,.8)*.5)]),'warm':lambda:F(sum(np.sin(2*np.pi*m(n)*tt(2.6)*(1+0)) for n in (57,60,64,69))*.09,.6,1.2),'whistle':lambda:seq([(0,F(glide(900,1400,.25))*.3),(.3,F(glide(1300,800,.35))*.3)]),'whistle2':lambda:F(np.sin(sw(2400+120*np.sign(np.sin(2*np.pi*26*tt(.6)))))*.4),'wind':lambda:noiseloop(3.6,200,900,lambda t:.8+.5*np.sin(2*np.pi*.5*t))*1.3,'rainbed':lambda:noiseloop(3.2,1500,7000,lambda t:1)*.22,
'crickets':lambda:seq([(i*.42+j*.05,F(np.sin(2*np.pi*4300*tt(.03)),.004,.01)*.18) for i in range(7) for j in range(3)]),'draw':lambda:F(bp(nz(.55),2200,6500)*np.abs(np.sin(2*np.pi*4*tt(.55)))*.55),'drum':lambda:seq([(i*.045,F(bp(nz(.06),300,4000)*np.exp(-tt(.06)*40))*(.25+i*.02)) for i in range(26)]),'fanfare':lambda:seq([(s,brass(m(n),d)+brass(m(n+4),d)*.7) for s,n,d in ((0,67,.16),(.18,67,.16),(.36,67,.16),(.54,72,.7))]),'fire':lambda:noiseloop(3,300,2600,lambda t:.6+.6*(rs.random(len(t))>.997))*.7,'foghorn':lambda:horn(68,2.0)*1.3,'horn':lambda:horn(),'gasp':lambda:F(bp(nz(.35),700,3500)*np.linspace(.1,1,int(.35*SR))**2*.9),'glass':lambda:seq([(rs.random()*.7,bell(2500+rs.integers(0,3500),.25)*.3) for i in range(26)]),'gull':gull,
'hooves':lambda:seq([(i*.21,knock(260+90*(i%2))*.5) for i in range(16)]),'knock':lambda:seq([(0,knock(300)),(.16,knock(300))]),'march':lambda:seq([(i*.25,(thud(70,.2) if i%2==0 else F(bp(nz(.1),900,5000)*np.exp(-tt(.1)*30)))*.55) for i in range(24)]),'press':lambda:seq([(i*.3,seq([(0,thud(95,.15)*.5),(.12,knock(700)*.3)])) for i in range(9)]),'sand':lambda:F(hp(nz(2),1800)*np.linspace(1,.2,2*SR)*.4,.05,.4),'cheer':cheer,'build':lambda:seq([(i*.19+rs.random()*.05,clang(.2)*.25 if i%3 else knock(300)*.5) for i in range(13)]),'crates':lambda:seq([(i*.13,thud(110+rs.integers(0,50),.18)*.45) for i in range(12)]),'bell':lambda:bell(392,2.2),'bigstep':lambda:thud(36,1.1)*1.5}
def _pan(): t=tt(.32); return F(np.sin(2*np.pi*880*t)*np.exp(-t*16)*.35+np.sin(2*np.pi*1318*np.maximum(t-.07,0))*np.exp(-np.maximum(t-.07,0)*13)*(t>.07)*.4,.004,.05)
def _c1(): t=tt(.5); return F((np.sin(2*np.pi*1975*t)*np.exp(-t*20)+np.sin(2*np.pi*2637*np.maximum(t-.08,0))*np.exp(-np.maximum(t-.08,0)*9)*(t>.08))*.35,.002,.08)
S['panel']=_pan; S['coin1']=_c1
def pl(f,d=.35,k=11): t=tt(d); return F((np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-t*9)+.2*np.sin(6*np.pi*f*t)*np.exp(-t*18))*np.exp(-t*k),.002,.02)
def pad(f,d): t=tt(d); return F(lp(ss.sawtooth(2*np.pi*f*t)+ss.sawtooth(2*np.pi*f*1.006*t+1),750),min(.8,d*.3),min(1,d*.35))*.3
def acc(f,d): t=tt(d); return F(lp(ss.square(2*np.pi*f*t)*.5+ss.sawtooth(2*np.pi*f*1.007*t)*.6,2300)*(1+.12*np.sin(2*np.pi*6*t)),.03,.06)*.28
def pno(f,d=1.6): t=tt(d); return F(sum(np.sin(2*np.pi*f*k*t)*a*np.exp(-t*(1.8+k)) for k,a in ((1,1),(2,.5),(3,.25),(4,.12))),.003,.1)*.7
shk=lambda:F(hp(nz(.05),6000)*np.exp(-tt(.05)*90))*.25; kick=lambda:thud(52,.25)*.7; snr=lambda:F(bp(nz(.14),700,6000)*np.exp(-tt(.14)*24))*.4
def loop(bpm,beats,ev): # ev: (beat, audio, gain, pan)
    n=int(beats*60/bpm*SR); b=np.zeros((n,2))
    for q,a,g,p in ev:
        i=int(q*60/bpm*SR)%n; a=np.asarray(a); 
        while len(a): 
            k=min(len(a),n-i); b[i:i+k,0]+=a[:k]*g*(1-max(0,p)); b[i:i+k,1]+=a[:k]*g*(1+min(0,p)); a=a[k:]; i=0
    return b
def sneaky():
    e=[];CH=[(45,[57,60,64]),(41,[57,60,65]),(38,[57,62,65]),(40,[56,59,64])]*2; M=[76,0,72,74,0,76,72,0,71,0,72,0,69,0,0,0,77,0,74,76,0,77,74,0,72,0,71,0,68,0,71,0,69,0,72,76,0,81,0,79,77,0,76,0,74,0,72,0,71,0,68,71,0,74,0,72,69,0,0,64,69,0,0,0]
    for b,(r,c) in enumerate(CH):
        for s in range(8):
            q=b*4+s*.5
            if s in(0,4): e.append((q,pl(m(r+(7 if s else 0)),.4),.6,0))
            if s in(2,6): e+=[(q,pl(m(n),.18),.16,p) for n,p in zip(c,(-.4,0,.4))]
            if M[b*8+s]: e.append((q,pl(m(M[b*8+s])),.2,.2))
            if s%2: e.append((q,shk(),.4,-.3))
    return loop(118,32,e)
def curious():
    e=[];CH=[(48,[60,64,67]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67])]*2; A=[0,1,2,1,0,2,1,2]
    for b,(r,c) in enumerate(CH):
        e.append((b*4,pl(m(r-12),.7,5),.6,0)); e.append((b*4+2.5,pl(m(r-5),.5,6),.4,0))
        for s in range(8): e.append((b*4+s*.5,pl(m(c[A[s]]+12),.3),.17,(-.3,.3)[s%2])); e.append((b*4+s*.5+.25,shk(),.25,0))
        if b%2: e+=[(b*4+x,pl(m(c[y]+24),.5,7),.14,.3) for x,y in((1,2),(1.5,1),(3,0))]
    return loop(112,32,e)
def waltz():
    e=[];CH=[(45,[57,60,64]),(40,[56,59,64]),(45,[57,60,64]),(38,[57,62,65]),(43,[59,62,65]),(48,[60,64,67]),(40,[56,59,62]),(45,[57,60,64])]; M=[[(0,76,1.5),(1.5,77,.5),(2,76,1)],[(0,74,2),(2,71,1)],[(0,72,1),(1,76,1),(2,81,1)],[(0,79,.5),(.5,77,1.5),(2,74,1)],[(0,77,1.5),(1.5,79,.5),(2,77,1)],[(0,76,2),(2,72,1)],[(0,74,1),(1,72,1),(2,71,1)],[(0,69,2.6)]]
    for b,(r,c) in enumerate(CH):
        e.append((b*3,pl(m(r),.5,7),.7,0)); 
        for s in(1,2): e+=[(b*3+s,acc(m(n),.16),.22,p) for n,p in zip(c,(-.3,0,.3))]
        e+=[(b*3+s,acc(m(n),d*.38),.3,.1) for s,n,d in M[b]]
    return loop(158,24,e)
def desert():
    e=[(0,pad(m(38),17),.5,0),(0,pad(m(45),17),.35,0)]; Sx=[62,63,66,67,69,70,73,74]; P=[(0,4),(.75,3),(1,2),(1.5,1),(2,0),(3,2),(3.5,3),(4,4),(5,5),(5.5,4),(6,3),(6.5,2),(7,3),(8,4),(8.75,5),(9,6),(9.5,7),(10,6),(11,5),(11.5,4),(12,3),(12.5,2),(13,1),(13.5,2),(14,0)]
    e+=[(q,pl(m(Sx[i]),.6,6),.32,.15) for q,i in P]
    for b in range(4): e+=[(b*4+x,kick(),.55,0) for x in(0,1.5,3)]+[(b*4+x,snr(),.22,.2) for x in(1,2,2.5,3.5)]
    return loop(100,16,e)
def tension():
    e=[(0,pad(m(33),17),.8,0),(8,pad(m(34),9),.5,0)]+[(i,knock(1800),.09,(-.4,.4)[i%2]) for i in range(16)]+[(i*4,thud(44,.8),.5,0) for i in range(4)]+[(i*2+1,pl(m([57,58,57,64,57,58,60,56][i]),.7,5),.2,.2) for i in range(8)]
    return loop(92,16,e)
def march():
    e=[];CH=[(43,[59,62,67]),(43,[59,62,67]),(48,[60,64,67]),(50,[57,62,66])]*2; M=[67,67,71,74,0,74,71,67,72,0,71,69,67,0,62,0,64,64,67,72,0,72,67,64,66,0,69,66,62,0,0,0]
    for b,(r,c) in enumerate(CH):
        for s in range(4): e.append((b*4+s,(kick() if s%2==0 else snr()),.6,0)); e.append((b*4+s,pl(m(r-(0 if s%2==0 else 5)),.3),.5,0))
        e+=[(b*4+3+x,snr(),.3,0) for x in(.5,.75)]
        for s in range(8):
            n=M[(b%4)*8+s]
            if n: e.append((b*4+s*.5,brass(m(n+(12 if b>3 else 0)),.24),.32,.1))
        e+=[(b*4+s+.5,brass(m(n),.1),.1,-.2) for s in range(4) for n in c]
    return loop(120,32,e)
def wonder():
    e=[];CH=[(48,[60,64,67,72]),(47,[59,62,67,74]),(45,[60,64,69,76]),(41,[60,65,69,72])]
    for b,(r,c) in enumerate(CH):
        e.append((b*8,pad(m(r-12),7.2),.55,0)); e+=[(b*8,pad(m(n),7.2),.28,p) for n,p in zip(c[:3],(-.4,0,.4))]
        for s in range(16): e.append((b*8+s*.5,pno(m(c[[0,1,2,3,2,1,2,3,0,2,3,2,1,2,3,2][s]]+(12 if s>7 else 0)),1.3),.13,(-.3,.3)[s%2]))
    return loop(84,32,e)
def sad():
    e=[];CH=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62])]; M=[(0,72,2),(3,71,1),(4,69,3),(8,72,1),(10,74,1),(12,76,3),(16,79,2),(19,76,1),(20,74,2),(24,71,2),(27,72,1),(28,74,3)]
    for b,(r,c) in enumerate(CH): e.append((b*8,pno(m(r-12),4),.45,0)); e+=[(b*8,pad(m(n),7.4),.26,p) for n,p in zip(c,(-.4,0,.4))]; e+=[(b*8+s,pno(m(c[int(s)%3]),1.6),.14,-.2) for s in range(1,8)]
    e+=[(q,pno(m(n),2.4),.36,.15) for q,n,d in M]; return loop(76,32,e)
def storm():
    e=[(0,pad(m(26),14),.9,0)];R=[38,38,41,38,38,44,41,38]
    for i in range(32): e.append((i*.5,F(lp(ss.sawtooth(2*np.pi*m(R[i//4]+12)*tt(.22)),900)*.4,.01,.05),.5,(-.2,.2)[i%2]))
    for b in range(4): e+=[(b*4+x,thud(48,.5),.7,0) for x in(0,.75,2)]; e.append((b*4,brass(m([50,53,56,55][b]),1.4),.35,0))
    return loop(132,16,e)

def rep(n,dt,f,j=.02): return lambda:seq([(i*dt+rs.random()*j,f()) for i in range(n)])
def voz(f0,f1,d,fo=(700,1200),n=.1,sh=1): t=tt(d); q=ss.sawtooth(sw(np.interp(t/d,np.linspace(0,1,len(f0)) if hasattr(f0,'__len__') else [0,1],f0 if hasattr(f0,'__len__') else [f0,f1])*(1+.01*np.sin(2*np.pi*6*t)))); return F(sum(bp(q+n*nz(d),f*.8,f*1.25) for f in fo)*np.sin(np.pi*np.clip(t/d,0,1))**sh,.02,.05)
def drip(): t=tt(.12); return F(np.sin(sw(700+1500*(t/.12)**1.5))*np.exp(-t*26))*.7
def motor(d=1.6,f=62): t=tt(d); q=f*np.minimum(1,.5+t*1.5); return F(lp(ss.square(sw(q))+.6*ss.sawtooth(sw(q*2.01)),700)*(.7+.3*np.sin(sw(q/2))),.05,.35)*.4
def meow(): return voz([420,760,700,430],0,.62,(1100,1900),.04,.6)*.9
def bark(): return seq([(0,voz([420,300],0,.13,(600,1100),.5)*1.4),(.24,voz([440,290],0,.15,(600,1100),.5)*1.4)])
def quack(): return seq([(0,voz([330,260],0,.14,(1200,2300),.3,.5)*1.2),(.2,voz([340,250],0,.17,(1200,2300),.3,.5)*1.2)])
def frogs(): return seq([(i*.09,voz([150,210],0,.075,(500,1400),.2,.5)*1.3) for i in range(5)])
def beep(f=1050,d=.11): t=tt(d); return F(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t),.003,.01)*.28
def squeak(): return F(glide(900,1500,.12)*.35+glide(1800,3000,.12)*.1,.01,.03)
def crunchf(): return F(bp(nz(.09),900,5000)*np.exp(-tt(.09)*34)*(rs.random(int(.09*SR))>.35))*1.1
S.update(drip=drip,spray=lambda:noiseloop(1.5,1800,7500,lambda t:.8+.2*np.sin(2*np.pi*9*t))*.35,zip=lambda:F(bp(nz(.5),1500,6500)*np.linspace(.3,1,int(.5*SR))*(.6+.4*np.sin(sw(np.linspace(40,190,int(.5*SR)))))),
squish=lambda:F(bp(nz(.24),250,1500)*np.abs(np.sin(2*np.pi*11*tt(.24)))*np.exp(-tt(.24)*5))*2.0,motor=motor,squeak=lambda:seq([(0,squeak()),(.17,squeak()*.8)]),crunch=lambda:seq([(0,crunchf()),(.07,crunchf()),(.16,crunchf()*.8)]),
dig=lambda:seq([(i*.42,seq([(0,F(bp(nz(.16),500,3500)*np.exp(-tt(.16)*16))*.9),(.17,thud(90,.15)*.35)])) for i in range(4)]),bark=bark,splash=lambda:seq([(0,thud(120,.2)*.5),(0,F(bp(nz(.9),500,6500)*np.exp(-tt(.9)*5.5))*.9)]+[(.35+rs.random()*.5,drip()*.4) for _ in range(7)]),
nope=lambda:seq([(0,brass(m(52),.2)),(.24,brass(m(46),.42))]),crumble=lambda:seq([(rs.random()**1.5*1.1,thud(120+rs.integers(0,160),.12)*.5) for _ in range(26)]+[(0,F(lp(nz(1.2),900)*np.exp(-tt(1.2)*3.2))*.8)]),bubbles=lambda:seq([(rs.random()*1.2,F(glide(260+rs.integers(0,260),700+rs.integers(0,600),.07))*.4) for _ in range(22)]),
beep=beep,waves=lambda:noiseloop(3.4,250,3200,lambda t:.25+.75*np.sin(np.pi*np.clip((t-.2)/3,0,1))**2)*.6,rain=lambda:noiseloop(2.8,1500,8000,lambda t:1)*.24,pour=lambda:F(bp(nz(1.4),700,3600)*(.7+.3*np.sin(2*np.pi*13*tt(1.4)))*np.minimum(1,tt(1.4)*5),.05,.3)*.45,click=lambda:knock(2400)*.45,
birds=lambda:seq([(rs.random()*2.2,F(np.sin(sw(3000+rs.integers(0,1300)+700*np.sin(2*np.pi*(14+rs.integers(0,12))*tt(.16))))*np.sin(np.pi*tt(.16)/.16))*.16) for _ in range(9)]),teeth=rep(16,.062,lambda:knock(1500)*.28,.004),chatter=rep(16,.062,lambda:knock(1500)*.28,.004),
sonar=lambda:F(np.sin(2*np.pi*930*tt(1.5))*np.exp(-tt(1.5)*2.6),.004,.2)*.4,sizzle=lambda:F(hp(nz(1.5),3800)*(.5+.5*(rs.random(int(1.5*SR))>.6)),.05,.5)*.3,quack=quack,mower=lambda:motor(2.0,88)*1.1,frog=frogs,drain=lambda:seq([(0,F(bp(nz(1.3),200,900)*(.5+.5*np.sin(sw(np.linspace(5,17,int(1.3*SR)))))*np.linspace(1,.6,int(1.3*SR)))*1.6),(.2,S['bubbles']())]),
clank=lambda:clang(.45)*.8,burner=lambda:F(lp(nz(1.5),1100)*np.minimum(1,tt(1.5)*9),.03,.4)*1.0,alarm=lambda:seq([(i*.15,F(np.sign(np.sin(2*np.pi*28*tt(.11)))*np.sin(2*np.pi*2350*tt(.11)),.003,.01)*.32) for i in range(8)]),write=lambda:F(bp(nz(.9),2500,7000)*np.abs(np.sin(2*np.pi*6*tt(.9)))*.45),
sneeze=lambda:seq([(0,F(bp(nz(.35),500,2500)*np.linspace(0,.7,int(.35*SR)))),(.4,F(bp(nz(.35),700,6000)*np.exp(-tt(.35)*9))*1.9),(.4,voz([520,260],0,.2,(700,1500),.4)*.9)]),screech=lambda:F(bp(ss.sawtooth(sw(np.interp(tt(.9),[0,.3,.9],[900,1150,620])*(1+.03*np.sin(2*np.pi*37*tt(.9))))),900,4200)+.3*bp(nz(.9),1500,5000),.02,.3)*.38,
musicbox=lambda:seq([(i*.19,bell(m(n+12),.8)*.32) for i,n in enumerate([76,79,84,79,76,79,83,79,74,77,81,77])]),meow=meow,chain=rep(9,.06,lambda:bell(1900+rs.integers(0,1400),.12)*.35),whistlefall=lambda:F(glide(2000,420,1.1)*.4,.03,.05),truck=lambda:seq([(0,motor(1.8,44)*1.5),(.3,beep(1200,.25)*.7),(.8,beep(1200,.25)*.7)]),
snore=lambda:seq([(0,voz([85,95],0,.85,(300,900),1.2)*.8),(1.15,F(bp(nz(.6),900,2400)*np.sin(np.pi*tt(.6)/.6))*.3)]),siren=lambda:F(np.sin(sw(720+260*np.sin(2*np.pi*1.6*tt(1.8))))*.4,.05,.3),scream=lambda:voz([560,980,900],0,.75,(1000,1700,2700),.15,.35)*1.0,radio=lambda:seq([(0,F(bp(nz(.16),1500,4000))*.35),(.16,beep(1450,.09)),(.27,F(bp(nz(.2),1500,4000))*.2)]),
knockwood=lambda:seq([(0,knock(520)),(.15,knock(520)),(.3,knock(560))]),hum=lambda:seq([(i*.24,F(sum(np.sin(2*np.pi*m(n)*k*tt(.24))*a for k,a in ((1,1),(2,.3),(3,.12))),.03,.05)*.3) for i,n in enumerate([60,62,64,60,67,65,64])]),freeze=lambda:seq([(rs.random()*.8,bell(2600+rs.integers(0,3000),.35)*.22) for _ in range(18)]),
crowd=lambda:noiseloop(2.6,350,1800,lambda t:.7+.3*np.sin(2*np.pi*3.1*t)*np.sin(2*np.pi*4.7*t))*.7,crash=lambda:seq([(0,thud(80,.4)),(.04,clang(.6)*.7),(.12,thud(130,.25)*.7),(.26,knock(330)),(.4,knock(400)*.7),(.5,knock(360)*.5)]))
S.update(gallo=lambda:voz([430,620,560,900,860,520],0,1.15,(1000,2000,3000),.12,.5)*1.1,elefante=lambda:F(bp(ss.sawtooth(sw(np.interp(tt(1.3),[0,.2,.8,1.3],[330,620,560,300])))+.6*nz(1.3),500,3200)*np.sin(np.pi*np.clip(tt(1.3)/1.3,0,1))**.5,.03,.2)*.55,hush=lambda:F(hp(nz(.5),2800)*np.sin(np.pi*tt(.5)/.5))*.4)
def bounce():
    e=[];CH=[(48,[60,64,67]),(43,[59,62,67]),(45,[60,64,69]),(41,[60,65,69])]*2; M=[79,0,76,0,79,81,79,0,74,0,71,74,0,0,71,0,76,0,72,76,0,81,79,76,77,0,76,74,72,0,74,0,79,0,84,0,83,81,79,0,74,0,79,78,79,0,71,0,76,0,81,0,79,76,72,0,77,76,74,72,71,74,72,0]
    for b,(r,c) in enumerate(CH):
        for q in range(4): e.append((b*4+q,kick() if q%2==0 else snr(),.5 if q%2==0 else .42,0))
        for q,k in ((0,0),(1.5,7),(2,0),(3.5,-5)): e.append((b*4+q,pl(m(r-12+k+12*(r-12+k<36)),.35,8),.62,0))
        for s in range(8):
            if s%2: e+=[(b*4+s*.5,pl(m(n),.14,16),.2,p) for n,p in zip(c,(-.35,0,.35))]
            e.append((b*4+s*.5+.25,shk(),.3,(-.3,.3)[s%2]))
            if M[b*8+s]: e.append((b*4+s*.5,pl(m(M[b*8+s]),.22,12),.27,.15))
    return loop(126,32,e)
def tiptoe():
    e=[];CH=[(45,[57,60,64]),(44,[56,59,64]),(43,[55,59,62]),(42,[57,60,62]),(41,[57,60,65]),(48,[55,60,64]),(40,[56,59,62]),(45,[57,60,64])]; M=[69,72,76,0,75,0,76,0,71,0,68,0,64,0,0,0,67,71,74,0,73,0,74,0,72,0,69,0,66,0,0,0,65,69,72,0,77,0,76,72,76,0,72,0,67,0,72,0,74,0,71,68,71,0,76,0,69,0,64,0,69,0,0,0]
    for b,(r,c) in enumerate(CH):
        e+=[(b*4,pl(m(r),.35,8),.7,0),(b*4+2,pl(m(r+7 if r<44 else r-5),.35,8),.55,0)]; e+=[(b*4+q,kick(),.36,0) for q in (0,2)]+[(b*4+q,snr(),.24,.1) for q in (1,3)]
        for s in range(8):
            if s in(2,3,6): e+=[(b*4+s*.5,pl(m(n),.12,18),.17,p) for n,p in zip(c,(-.4,0,.4))]
            if M[b*8+s]: e.append((b*4+s*.5,pl(m(M[b*8+s]),.2,12),.27,.2))
            if s%2: e.append((b*4+s*.5,shk(),.45,-.3))
    return loop(122,32,e)

_LP={}
def LPf(k):
    if k not in _LP: x=globals()[k](); _LP[k]=x/np.sqrt((x**2).mean())
    return _LP[k]
rms=lambda x:np.sqrt((x**2).mean())
def mix(tim,sfx,vo,moods,out,vol=.20,fxg=.42):
    """moods=[(t0,t1,nombre)]; out: ruta sin extensión -> out.wav (mezcla) y out_bed.wav (sin voces)"""
    DUR=tim['dur']+.15; N=int(DUR*SR); fx=np.zeros((N,2),'f4'); miss=set()
    for t,n,g in sfx:
        if n not in S: miss.add(n); continue
        a=np.asarray(S[n](),'f4'); i=int(t*SR); a=a[:max(0,N-i)]; pan=(rs.random()-.5)*.3; fx[i:i+len(a),0]+=a*g*(1-max(0,pan)); fx[i:i+len(a),1]+=a*g*(1+min(0,pan))
    if miss: print('FALTAN',miss)
    mu=np.zeros((N,2),'f4')
    for a,b,md in moods:
        n0=int(max(0,a)*SR);n1=min(N,int(b*SR)); L=LPf(md); k=n1-n0; x=np.tile(L,(k//len(L)+1,1))[:k].copy(); fi=int(.03*SR if a<.2 else .2*SR); fo=int(min(.35,(b-a)*.3)*SR); x[:fi]*=np.linspace(0,1,fi)[:,None]; x[-fo:]*=np.linspace(1,0,fo)[:,None]; mu[n0:n1]+=x
    v,sr=sf.read(vo,dtype='float32'); v=ss.resample_poly(v,147,80); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=ss.sosfilt(ss.butter(2,80,'high',fs=SR,output='sos'),v); v=v+.22*bp(v,2500,6500); v*=.72/np.percentile(np.abs(v),99.9); v=np.tanh(v*1.2)/np.tanh(1.2)
    ev=ss.sosfilt(ss.butter(1,3,'low',fs=SR,output='sos'),np.abs(v)); g=(1/(1+np.clip(ev*5,0,1.6)))[:,None]; r=rms(v[np.abs(v)>.02]); X=np.tanh(fx*.6)*fxg; M=mu*r*vol
    A=np.tanh((v[:,None]+M*g+X*(.55+.45*g))*.85); B=np.tanh((M+X)*.85); sf.write(out+'.wav',A*.9,SR); sf.write(out+'_bed.wav',B*.9,SR); return DUR

def _groan(d=1.8):
    t=tt(d); f=70+18*np.sin(2*np.pi*1.1*t)+10*np.sin(2*np.pi*3.7*t); p=sw(f); return F((np.sin(p)+.6*np.sin(2.01*p)+.45*np.sin(3.03*p+1)+.3*np.sin(5.1*p))*(.35+.3*np.sin(2*np.pi*.8*t)**2)*.5,.15,.5)
def _coo():
    t=tt(.55); return seq([(0,F(np.sin(sw(420+60*np.sin(np.pi*t/.55)+14*np.sin(2*np.pi*22*t)))*.32,.05,.12)),(.62,F(np.sin(sw(380+50*np.sin(np.pi*t/.55)+14*np.sin(2*np.pi*22*t)))*.3,.05,.15))])
def _harp(): return seq([(i*.055,bell(m([60,64,67,71,72,76,79,83,84][i]),1.2)*.28) for i in range(9)])
def _honk(): return seq([(0,F(brass(m(65),.22)+brass(m(69),.22),.01,.04)),(.32,F(brass(m(65),.4)+brass(m(69),.4),.01,.06))])*.7
def _bee():
    t=tt(1.8); return F(np.sign(np.sin(sw(190+22*np.sin(2*np.pi*2.2*t))))*.12+np.sin(sw(385+40*np.sin(2*np.pi*2.2*t)))*.15,.15,.4)
def _circus(): return seq([(i*.17,pl(n,.2)*.0+brass(m(n),.14)*.55) for i,n in enumerate([72,71,70,71,70,69,68,67])]) if 0 else seq([(i*.15,brass(m(n),.13)*.6) for i,n in enumerate([72,71,70,71,70,69,68,69,68,67,66,65])])
S.update({'metalgroan':_groan,'coo':_coo,'harp':_harp,'honk':_honk,'bee':_bee,'circus':_circus,'boing':S['spring'],'flap':lambda:seq([(i*.07,F(bp(nz(.06),300,2200)*.5,.01,.03)) for i in range(14)]),'gulp':lambda:seq([(0,F(glide(180,420,.12))*.6),(.2,F(glide(170,380,.14))*.6),(.42,F(glide(160,460,.16))*.6)]),'phone':lambda:seq([(i*.05,bell(1650 if i%2 else 1320,.12)*.4) for i in range(18)]),'rip':lambda:F(bp(nz(.9),900,5200)*(.4+.6*(np.sin(2*np.pi*31*tt(.9))>0))*.6,.01,.2)})

def _yodel():
    o=[]; t0=0
    for n,d in ((62,.22),(71,.18),(62,.18),(74,.30),(66,.16),(74,.16),(71,.5)):
        t=tt(d); f=m(n)*(1+.012*np.sin(2*np.pi*6*t)); p=sw(f); o.append((t0,F((np.sin(p)+.5*np.sin(2*p)+.25*np.sin(3*p))*.34,.015,.04))); t0+=d
    return seq(o)
def _goat():
    t=tt(.8); f=430+40*np.sin(2*np.pi*.8*t); p=sw(f); return F((np.sin(p)+.7*np.sin(2*p)+.5*np.sin(3*p)+.3*np.sin(5*p))*(.6+.4*np.sin(2*np.pi*13*t))*.28,.03,.2)
def _drill():
    t=tt(1.8); return F((bp(nz(1.8),500,3800)*.7+np.sin(2*np.pi*62*t)*.2)*(.45+.55*(np.sin(2*np.pi*23*t)>0))*.55,.05,.25)
S.update({'yodel':_yodel,'goat':_goat,'drill':_drill})
