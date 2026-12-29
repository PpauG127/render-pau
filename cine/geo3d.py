"""Mapas reales -> mallas con relieve y canto redondeado (numpy puro; Blender las recibe hechas)."""
import json,numpy as np,triangle as tr,shapely,cv2,os
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
B="/home/claude/cine/" if os.path.isdir("/home/claude/cine/package") else os.path.dirname(os.path.abspath(__file__))+"/"
_T=json.load(open(B+"package/countries-10m.json"));_tr=_T["transform"];_A=[]
for a in _T["arcs"]:
    p=np.cumsum(np.array(a,float),0);_A.append(p*_tr["scale"]+_tr["translate"])
def _ring(ix):
    o=[]
    for i in ix:
        q=_A[i] if i>=0 else _A[~i][::-1];o.append(q if not o else q[1:])
    return np.concatenate(o)
def paises():
    D={}
    for g in _T["objects"]["countries"]["geometries"]:
        P=[g["arcs"]] if g["type"]=="Polygon" else g.get("arcs",[]) if g["type"]=="MultiPolygon" else []
        D.setdefault(g["properties"]["name"],[]).extend([[_ring(r) for r in p] for p in P])
    return D
def xyz(lon,lat):
    a,b=np.radians(lon),np.radians(lat);return np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)],-1)
def base(lon,lat):
    n=xyz(lon,lat);e=np.array([-np.sin(np.radians(lon)),np.cos(np.radians(lon)),0.]);return e,np.cross(n,e),n
def laea(lon,lat,c):
    e,no,n=base(*c);v=xyz(lon,lat);k=np.sqrt(2/np.maximum(1e-9,1+v@n));return np.stack([k*(v@e),k*(v@no)],-1)
def inv(p,c):
    e,no,n=base(*c);r=np.linalg.norm(p,axis=-1);s=2*np.arcsin(np.clip(r/2,0,1));f=np.where(r>1e-12,np.sin(s)/np.maximum(r,1e-12),1)
    return np.cos(s)[:,None]*n+f[:,None]*(p[:,:1]*e+p[:,1:]*no)
_bump=None
def elev(lon,lat):
    global _bump
    if _bump is None:_bump=cv2.GaussianBlur(cv2.imread(B+"tex/Bump.jpg",0).astype(np.float32)/255,(0,0),1.6)
    H,W=_bump.shape;u=((lon+180)/360*W-.5).astype(np.float32);v=((90-lat)/180*H-.5).astype(np.float32)
    from scipy.ndimage import map_coordinates as mc;return mc(_bump,[np.clip(v,0,H-1),u%W],order=1,mode='nearest')
def plano(polis,c,sim=0,hueco=0,amin=0,radio=None):
    """polígonos lon/lat -> shapely en el plano LAEA centrado en c (radio unidad)"""
    O=[]
    for p in polis:
        q=[laea(r[:,0],r[:,1],c) for r in p];s=Polygon(q[0],[h for h in q[1:] if len(h)>3]).buffer(0)
        if sim:s=s.simplify(sim)
        if hueco:s=s.buffer(-hueco,join_style=1)
        for g in (s.geoms if hasattr(s,"geoms") else [s]):
            if g.is_empty or g.area<amin:continue
            if radio and np.hypot(*g.representative_point().coords[0])>radio:continue
            O.append(g)
    return O
def malla(g,area,canto,paso):
    """triangula g; devuelve pts, tris, borde(ds listas de índices), d (0 borde..1 dentro del canto)"""
    P=[];S=[];H=[];R=[]
    for k,r in enumerate([g.exterior,*g.interiors]):
        q=np.array(shapely.segmentize(r,paso).coords)[:-1]
        if len(q)<3:continue
        if k and Polygon(q).area<area*.5:continue
        i=len(P);n=len(q);R.append((i,n));P.extend(q);S+= [[i+a,i+(a+1)%n] for a in range(n)]
        if k:H.append(np.array(Polygon(q).representative_point().coords[0]))
    d=dict(vertices=np.array(P),segments=np.array(S))
    if H:d["holes"]=np.array(H)
    # anillo interior para que el canto redondo tenga vértices
    ex=[]
    for f in(.25,.6,1.):
        b=g.buffer(-canto*f)
        for q in(b.geoms if hasattr(b,"geoms") else [b]):
            if q.is_empty:continue
            for r in [q.exterior,*q.interiors]:ex.append(np.array(shapely.segmentize(r.simplify(paso*.2),paso*1.2).coords)[:-1])
    if ex:
        e=np.concatenate(ex);e=e[shapely.contains_xy(g,e[:,0],e[:,1])];d["vertices"]=np.concatenate([d["vertices"],e])
    t=tr.triangulate(d,f"pq20a{area:.10f}YY");V=t["vertices"];dist=shapely.distance(shapely.boundary(g),shapely.points(V));return V,t["triangles"],R,np.clip(dist/canto,0,1)
def losa(polis,c,modo,R=10.,alto=.1,fondo=-.05,relieve=0.,canto=.004,area=2e-6,paso=.004,sim=0,hueco=0,amin=0,radio=None,esc=1.,uvc=None):
    """modo 'globo' (radial) o 'plano' (losa recta, x,y -> x,z; frente hacia -y). Devuelve dict de arrays con uv de bandera y uv de mundo."""
    G=plano(polis,c,sim,hueco,amin,radio);v=[];f=[];uv1=[];uv2=[];nt=0;mayor=max(G,key=lambda g:g.area);b=uvc or mayor.bounds;N=[]
    for g in G:
        V,T,RR,d=malla(g,area,canto,paso);u=inv(V,c);lon=np.degrees(np.arctan2(u[:,1],u[:,0]));lat=np.degrees(np.arcsin(np.clip(u[:,2],-1,1)));lon=c[0]+(lon-c[0]+180)%360-180
        perf=np.sqrt(1-(1-d)**2);h=alto*(.35+.65*perf)+(elev(lon,lat)*relieve*np.clip(d*1.0,0,1) if relieve else 0)
        put=(lambda hh:u*(R+hh)[:,None]) if modo=="globo" else (lambda hh:np.stack([V[:,0]*esc,-hh,V[:,1]*esc],-1))
        top=put(h);bi=np.concatenate([np.arange(i,i+n) for i,n in RR]);bot=put(np.full(len(V),fondo))[bi];o=nt;v+=[top,bot]
        wu=np.stack([(V[:,0]-b[0])/(b[2]-b[0]),(V[:,1]-b[1])/(b[3]-b[1])],-1);wm=np.stack([(lon+180)/360,(lat+90)/180],-1);uv1+=[wu,wu[bi]];uv2+=[wm,wm[bi]]
        f.append(T+o);k=len(V);pos={a:j for j,a in enumerate(bi)}
        for i,n in RR:
            a=np.arange(i,i+n);z=np.roll(a,-1);ja=o+k+np.array([pos[q] for q in a]);jz=o+k+np.array([pos[q] for q in z]);s=np.stack([a+o,ja,jz],-1),np.stack([a+o,jz,z+o],-1);f+=list(s)
        nt+=len(V)+len(bi)
    F=np.concatenate(f).astype(np.int32)
    return dict(v=np.concatenate(v).astype(np.float32),f=F,uv1=np.concatenate(uv1).astype(np.float32),uv2=np.concatenate(uv2).astype(np.float32),b=np.array(b))
