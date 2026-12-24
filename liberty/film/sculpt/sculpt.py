import numpy as np, sys
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates, gaussian_filter
import fast_simplification as fs
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r):
    q=[(p[i]-c[i])/r[i] for i in range(3)]; k0=np.sqrt(q[0]**2+q[1]**2+q[2]**2); k1=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)))+1e-6; return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=np.array(a,float);b=np.array(b,float);d=b-a; t=sum((p[i]-a[i])*d[i] for i in range(3))/(d@d); t=np.clip(t,0,1)
    return np.sqrt(sum((p[i]-a[i]-t*d[i])**2 for i in range(3)))-(ra+(rb-ra)*t)
def poly(p,pts,rs,k=.03):
    f=None
    for i in range(len(pts)-1):
        c=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]); f=c if f is None else smin(f,c,k)
    return f
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mirror(p): return [np.abs(p[0]),p[1],p[2]]
def fold(x,sh=.62):  # pliegue: cresta redonda y valle estrecho
    s=.5+.5*np.sin(x); return 1-(1-s)**1.0*1.0 if sh is None else s**sh
# ---------- CABEZA (origen centro del craneo; cuello hacia abajo) ----------
def head(p):
    x,y,z=p; m=mirror(p); mx=m[0]
    f=ell(p,(0,.10,-.04),(.395,.50,.47)); f=smin(f,ell(p,(0,-.13,.09),(.300,.42,.345)),.12)
    f=smin(f,ell(m,(.150,-.365,.13),(.135,.12,.19)),.12)          # mandibula
    f=smin(f,ell(p,(0,-.462,.300),(.105,.085,.095)),.09)         # menton
    f=smin(f,ell(m,(.190,-.065,.270),(.11,.115,.085)),.11)        # pomulos
    f=smin(f,ell(p,(0,.30,.265),(.29,.18,.165)),.10)             # frente
    f=smax(f,-ell(m,(.160,.085,.500),(.128,.074,.120)),.055)      # cuenca
    f=smin(f,poly(m,[(.050,.172,.432),(.150,.198,.405),(.285,.150,.300)],[.026,.028,.020],.02),.045)  # ceja
    f=smin(f,poly(p,[(0,.27,.400),(0,.12,.440),(0,-.060,.512)],[.040,.034,.040]),.032)   # nariz griega
    f=smin(f,ell(p,(0,-.078,.505),(.042,.036,.046)),.02); f=smin(f,ell(m,(.046,-.080,.462),(.034,.032,.042)),.018); f=smax(f,-ell(m,(.028,-.116,.492),(.014,.010,.022)),.010)
    # ojo con parpados: cascara alrededor del globo, abierta en almendra
    ec=(.155,.078,.322); f=smin(f,ell(m,ec,(.092,.080,.084)),.010)
    alm=((mx-.155)/.084)**2+((y-.070-.030*(mx-.155)*2)/.037)**2-1
    lids=smax(ell(m,ec,(.110,.100,.103)),-alm*.030,.008); lids=smax(lids,np.abs(y-.078)-.085,.02); f=smin(f,lids,.016)
    f=smax(f,-ell(m,(.150,.080,.408),(.020,.022,.016)),.006)      # pupila tallada
    # boca llena y seria
    f=smin(f,ell(p,(0,-.245,.365),(.125,.085,.075)),.07)
    up=poly(m,[(0,-.226,.424),(.034,-.214,.424),(.075,-.232,.408),(.120,-.258,.378)],[.022,.026,.020,.008]); dn=poly(m,[(0,-.286,.418),(.050,-.283,.410),(.108,-.264,.380)],[.031,.027,.009])
    f=smin(f,up,.016); f=smin(f,dn,.016); ym=np.interp(mx,[0,.04,.09,.135],[-.256,-.251,-.257,-.272]); f=f+.017*np.exp(-((y-ym)/.0085)**2)*ss(.142,.115,mx)*(z>.2)
    f=smax(f,-ell(p,(0,-.160,.488),(.013,.030,.020)),.018); f=smax(f,-ell(p,(0,-.340,.440),(.080,.022,.028)),.045)
    f=smin(f,ell(m,(.392,-.03,-.02),(.045,.11,.075)),.03)
    # cuello con la linea del esternocleido
    n=cap(p,(0,-.98,-.10),(0,-.38,-.06),.325,.245); n=smin(n,poly(m,[(.215,-.45,-.05),(.07,-.88,.215)],[.045,.04]),.10); f=smin(f,n,.07); f=smin(f,ell(p,(0,-1.02,-.02),(.62,.20,.42)),.16)
    # ---- pelo: raya al medio y mechones ondulados que barren hacia atras sobre las orejas
    az=np.arctan2(mx,z+.05); R=ell(p,(0,.10,-.05),(.415,.515,.490))
    A=[0,.25,.55,.85,1.10,1.35,1.60,2.0,2.5,3.15]; Y=[.315,.290,.232,.140,.030,-.085,-.17,-.26,-.36,-.40]
    hl=np.interp(az,A,Y); u=(y-hl)*np.interp(az,[0,.8,1.4,3.15],[.95,.80,.9,1.])
    wv=.030*np.sin(5.2*az+13*u+.4); uu=u+wv*ss(.0,.10,u)
    st=np.sin(2*np.pi*uu/.105+.6*np.sin(6*az)); lock=.034*(np.sqrt(np.clip(.5+.5*st,0,1))-.45)+.006*np.sin(2*np.pi*uu/.026+2*np.sin(5*az))
    th=.098*ss(-.012,.050,u)*np.interp(az,[0,.2,.6,3.15],[.70,.92,1,1])+lock*ss(.0,.05,u)-.030*np.exp(-(x/.020)**2)*(z>0)
    hair=smax(R-th,-(u+.004)*.7,.012); f=smin(f,hair,.010)
    # moño bajo y tirabuzones en la nuca
    bn=ell(p,(0,-.12,-.56),(.20,.20,.17)); bn=bn-.018*np.sin(16*np.arctan2(y+.12,x)+26*np.sqrt(x*x+(y+.12)**2)); f=smin(f,bn,.04)
    for q0,ph in (([(.345,-.10,-.14),(.352,-.36,-.17),(.318,-.60,-.10),(.330,-.86,.05)],0),([(.27,-.14,-.33),(.25,-.42,-.32),(.23,-.70,-.24)],2.)):
        c=poly(m,q0,[.070,.066,.058,.030][:len(q0)],.04); tw=np.arctan2(z-q0[1][2],mx-q0[1][0]); f=smin(f,c+.014*np.sin(2*tw+34*y+ph),.022)
    return f
# ---------- CUERPO ----------
PH=[0,.35,1.2,2.2,3.2,4.0,4.6,5.1,5.5,5.8,6.05,6.4]; PX=[1.22,1.14,1.04,1.02,1.03,1.0,.93,.93,.92,.78,.5,.3]; PZ=[1.02,.96,.86,.80,.78,.74,.66,.66,.58,.47,.36,.28]
def body(p):
    x,y,z=p; h=np.clip(y,0,6.4); cx=np.interp(h,[0,3,4.6,6.4],[.05,.05,.0,0]); X=x-cx; rx=np.interp(h,PH,PX); rz=np.interp(h,PH,PZ)
    q=np.sqrt((X/rx)**2+(z/rz)**2)+1e-6; th=np.arctan2(z/rz,X/rx); sc=np.minimum(rx,rz)
    # rodilla derecha (x-) adelantada: tela lisa y tensa
    kn=np.exp(-((th-2.02)/.33)**2)*np.exp(-((h-2.35)/.95)**2)
    amp=.15*np.clip(1.25-h/5.6,.25,1)*(1-.88*np.exp(-((th-2.02)/.36)**2)*ss(.6,1.6,h)*(1-ss(3.3,4,h)))
    ph=15*th+.55*np.sin(h*1.1+3*th)+.5*np.sin(2.1*th+1)*h*.35
    fo=amp*(fold(ph,.7)-.55)+.035*np.sin(31*th+1.4*h)*np.clip(1-h/5,0,1)
    f=(q-1-fo/np.maximum(sc,.3)-.30*kn)*sc*.8
    f=smin(f,ell(p,(0,5.62,-.02),(.98,.36,.45)),.14)
    m=[np.abs(x),y,z]; f=smin(f,ell(m,(.37,5.02,.40),(.31,.30,.27)),.14)
    f+= .028*np.sin(26*(x+.35*np.abs(x))+3*np.sin(3*y))*ss(4.5,4.9,y)*(1-ss(5.75,5.95,y))
    # escote en V con pliegues
    v=np.abs(x)*1.1+5.35; f+=.03*np.exp(-((y-v-.18)/.05)**2)*(z>0)-.035*np.exp(-((y-v-.06)/.06)**2)*(z>0)*(np.abs(x)<.6)
    # ---- manto: pliegues que salen en abanico del antebrazo izquierdo
    fr=ss(-.35,.25,z); xs=X/rx
    top=np.where(z>-.1, 4.25+1.75*ss(-.75,.75,xs), 0)*fr + (1-fr)*(4.7+1.2*ss(-.6,.7,xs))
    bot=(1.75+1.05*ss(-.8,.55,xs)-.9*ss(.55,1.0,xs))*fr+(1-fr)*(1.55+.5*xs)
    zz=.10*np.sin(9*th); bot=bot+zz
    ax=xs*1.0-.98; ay=(h-4.62); phi=np.arctan2(ay,-ax+.05); rr=np.sqrt(ax**2+ay**2)
    fan=fold(19*phi+1.2*np.sin(2.2*rr)+.4,.75); back=fold(13*th+2.4*h,.75)
    A=.125*ss(.15,.7,rr); fm=(fan*fr+back*(1-fr)-.5)*A
    roll=.12*np.exp(-((h-top+.12)/.15)**2)+.05*np.exp(-((h-bot-.05)/.07)**2)
    g=(q-1-(.17+fm+roll)/np.maximum(sc,.3)-.24*kn)*sc*.8
    g=smax(g,(bot-y)*.8,.03); g=smax(g,(y-top)*.7,.05); f=smin(f,g,.02)
    # paño sobre el hombro izquierdo
    sh=poly(p,[(.66,5.62,.32),(.80,5.80,.02),(.72,5.58,-.40)],[.15,.19,.18],.1)+.03*np.sin(24*x+6*y); f=smin(f,sh,.08)
    # brazo izquierdo envuelto
    arm=poly(p,[(.86,5.55,-.02),(1.12,4.72,.02),(1.02,4.50,.42)],[.33,.31,.27],.12)+.032*np.sin(20*(y+.5*z)+6*x); f=smin(f,arm,.09)
    fa=poly(p,[(1.04,4.52,.35),(.92,4.46,.92)],[.20,.14],.05); f=smin(f,fa,.03)
    # caída del manto bajo el antebrazo: columna plegada
    cxw=1.02; w=np.sqrt(((x-cxw)/.24)**2+((z-.42)/.40)**2); a2=np.arctan2(z-.42,(x-cxw)*1.6); hem=1.75+.45*fold(4*a2+1,1)
    c=(w-1-.20*(fold(7*a2+.6*np.sin(y*1.3),.7)-.5)-.10*(4.4-y)*.35)*.24*.75; c=smax(c,(hem-y)*.8,.03); c=smax(c,y-4.55,.12); f=smin(f,c,.05)
    # mano izquierda sujetando el borde inferior de la tabla
    f=smin(f,ell(p,(.90,4.42,.99),(.17,.10,.16)),.05)
    for i in range(4): f=smin(f,poly(p,[(.74+i*.095,4.40,1.02),(.74+i*.095,4.44,1.17),(.745+i*.095,4.60,1.165)],[.05,.05,.042],.02),.012)
    # pies
    def foot(px,pz,s,up):
        S=1.35
        if up:  # talón levantado, planta apoyada en los dedos
            ff=poly(p,[(px,1.35,pz+.55),(px,.78,pz-.02),(px,.42,pz+.02)],[.24,.19,.17],.1)
            ff=smin(ff,poly(p,[(px,.62,pz-.12),(px,.34,pz+.10),(px+.02,.13,pz+.42)],[.17,.175,.16],.08),.08)
            zf=pz+.44
        else:
            ff=poly(p,[(px,.30,pz-.55),(px,.24,pz-.15),(px+.02,.13,pz+.18)],[.24,.21,.16],.08); zf=pz+.22
        for i in range(5):
            x0=px+s*(.17-i*.082); L=.27-i*.028; r=.075-i*.007
            ff=smin(ff,poly(p,[(x0,.13,zf-.02-i*.02),(x0+s*.012,.13,zf+L*.55-i*.03),(x0+s*.02,.075,zf+L-i*.035)],[r,r,r*.95],.02),.022)
        sole=smax(np.sqrt(((x-px)/.29)**2+((z-(zf-.10))/.44)**2)-1,np.abs(y-.02)-.02,.01)*.28 if not up else None
        return ff if sole is None else smin(ff,sole,.01)
    # la tela cae sobre el empeine delantero y sobre el talón levantado
    def drape(a,b,ra,rb,ph,cut):
        w=.040*np.sin(17*(x-a[0])+ph)*ss(a[1],b[1],y)+.018*np.sin(31*(x-a[0])+2*y+ph); d=cap(p,a,b,ra,rb)-w; return smax(d,(cut+.05*np.sin(17*(x-a[0])+ph)-y),.03)
    f=smin(f,drape((.42,2.1,.50),(.42,.42,.80),.26,.34,.6,.33),.16)
    f=smin(f,drape((-.42,3.1,-.35),(-.42,.80,-1.06),.22,.30,.2,.60)-.035*np.sin(19*x+2)*ss(2.6,1.2,y)*(z<-.5),.30)  # el pie delantero es foot.bin
    f=smax(f,-ell(p,(0,6.42,.08),(.56,.66,.60)),.05)
    f=smax(f,-y,.01)
    return f
# ---------- BRAZO DERECHO (origen hombro, hacia +y) ----------
def arm(p):
    x,y,z=p
    f=poly(p,[(0,-.1,0),(.0,.42,.0),(0,.95,.03),(0,1.32,.02),(0,1.74,0)],[.31,.285,.235,.215,.145],.12)
    a=np.arctan2(z,x); r=np.sqrt(x*x+z*z); hem=.72+.16*np.sin(a*2+.6)+.05*np.sin(9*a)
    R=np.interp(y,[-.62,-.45,-.2,.1,.5,.95],[.06,.24,.42,.46,.41,.36]); s=(r-R-.085*(fold(10*a+2.2*y,.75)-.5)-.05*np.exp(-((y-hem+.05)/.06)**2))*.7
    s=smax(s,y-hem,.03); f=smin(f,s,.025)
    # mano: puño alrededor del mango
    f=smin(f,ell(p,(0,1.90,-.03),(.155,.17,.15)),.06); f=smin(f,ell(p,(.02,2.06,-.02),(.17,.16,.16)),.05)
    for i in range(4):
        yy=1.90+i*.088; k=1-abs(i-1.5)*.05
        f=smin(f,poly(p,[(-.17*k,yy,-.03),(-.17*k,yy+.01,.12),(-.04,yy+.012,.205*k),(.10,yy+.01,.165*k)],[.05,.052,.05,.042],.02),.010)
    f=smin(f,poly(p,[(.15,1.90,.02),(.20,2.05,.10),(.12,2.17,.19)],[.062,.056,.044],.02),.02)
    return f
# ---------- PIE DELANTERO con sandalia (izquierdo: pulgar hacia -x; punta hacia +z) ----------
def footL(p):
    x,y,z=p; y=y-.065; p=[x,y,z]
    f=poly(p,[(0,.50,-.50),(0,.44,-.36),(-.01,.33,-.16),(-.01,.19,.10)],[.15,.16,.16,.125],.10)
    f=smin(f,ell(p,(0,.17,-.47),(.155,.18,.17)),.07)                         # talón
    f=smin(f,ell(p,(-.05,.10,.16),(.15,.105,.28)),.06); f=smin(f,ell(p,(.09,.085,.13),(.14,.085,.26)),.05)
    f=smin(f,ell(p,(-.155,.09,.27),(.09,.085,.12)),.04)                      # juanete
    m=[np.abs(x),y,z]; f=smin(f,ell(m,(.125,.42,-.42),(.05,.06,.06)),.05)     # tobillo
    T=[(-.165,.40,.67,.074),(-.030,.40,.665,.052),(.062,.375,.615,.048),(.142,.33,.545,.044),(.208,.27,.465,.040)]
    for i,(x0,z0,z1,r) in enumerate(T):
        dx=-.012 if i==0 else .012*i; g=poly(p,[(x0,.10,z0-.08),(x0+dx*.5,.118 if i else .095,(z0+z1)/2+.01),(x0+dx,.062,z1-r*.6)],[r*.95,r*.92,r],.02)
        g=smin(g,ell(p,(x0+dx,.055,z1-r*.55),(r*1.08,r*.95,r*1.05)),.015); f=smin(f,g,.014)
        nz=[x-(x0+dx),(y-(.062+r*.80))*.94+(z-(z1-r*.35))*.34,(z-(z1-r*.35))*.94-(y-(.062+r*.80))*.34]
        f=smin(f,ell(nz,(0,0,0),(r*.60,r*.17,r*.62)),.004)                    # uña
    f=smax(f,-y,.008)
    # suela
    d2=lambda cx,cz,rx,rz:(np.sqrt(((x-cx)/rx)**2+((z-cz)/rz)**2)-1)*min(rx,rz)
    o=smin(smin(d2(0,-.44,.205,.23),d2(.01,.22,.30,.38),.22),d2(-.13,.50,.19,.25),.10); sole=smax(o,np.abs(y+.02)-.045,.012)
    # correas
    def band(q,w): return smax(smax(f-.020,np.abs(q)-w,.008),-(f+.03),.01)
    st=band(z*.93-.36*y-.17-.10*x,.046)
    st=np.minimum(st,poly(p,[(-.098,.10,.44),(-.090,.205,.30),(-.06,.245,.17)],[.024,.026,.026],.02))
    f=np.minimum(f,st); return np.minimum(f,sole)
def build(fn,lo,hi,d,n,name,ao=(.05,.12,.25,.45)):
    ax=[np.arange(lo[i],hi[i]+d,d,dtype=np.float32) for i in range(3)]; V=np.empty([len(a) for a in ax],np.float32)
    for i in range(0,len(ax[1]),24):
        yy=ax[1][i:i+24]; G=np.meshgrid(ax[0],yy,ax[2],indexing='ij'); V[:,i:i+24]=fn(G)
    v,f,_,_=marching_cubes(V,0,spacing=(d,)*3); v=v.astype(np.float32); f=f[:,::-1].astype(np.uint32) if False else f.astype(np.uint32)
    # componente mayor
    if len(f)>n: v,f=fs.simplify(v,f,target_count=n)
    # normales desde el campo
    c=(v/d).T; g=np.stack([map_coordinates(np.gradient(V,axis=i),c,order=1,mode='nearest') for i in range(3)],1); nn=g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
    # orientacion
    fnm=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); 
    if (fnm*nn[f[:,0]]).sum()<0: f=f[:,::-1]
    occ=np.zeros(len(v),np.float32); W=0
    for s in ao:
        dd=map_coordinates(V,((v+nn*s)/d).T,order=1,mode='nearest'); w=1/(1+3*s); occ+=w*np.clip((s-dd)/s,0,1); W+=w
    occ/=W; a=np.clip(1-1.35*occ,.0,1)
    v+=np.array(lo,np.float32); f=np.ascontiguousarray(f)
    import struct
    with open(name,'wb') as o:
        o.write(struct.pack('<II',len(v),len(f))); o.write(v.astype('<f4').tobytes()); o.write((nn*127).astype(np.int8).tobytes()); o.write((a*255).astype(np.uint8).tobytes()); pad=(-(len(v)*4))%4; o.write(b'\0'*pad); o.write(f.astype('<u4').tobytes())
    print(name,V.shape,len(v),len(f),'ao',a.mean().round(2))
if __name__=='__main__':
    w=sys.argv[1:] or ['head','arm','body','foot']
    if 'head' in w: build(head,(-.75,-1.25,-.85),(.75,.75,.72),.0105,60000,'head.bin',(.03,.07,.14,.25))
    if 'arm' in w: build(arm,(-.7,-.75,-.7),(.7,2.4,.7),.017,16000,'arm.bin',(.04,.1,.2))
    if 'body' in w: build(body,(-1.6,-.06,-1.95),(1.6,6.3,1.95),.028,84000,'body.bin')
    if 'foot' in w: build(footL,(-.42,-.03,-.80),(.42,1.15,.80),.0095,34000,'foot.bin',(.03,.07,.16))
