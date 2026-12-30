import * as T from 'three';
export {T};
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), mix=(a,b,t)=>a+(b-a)*t;
export const ss=(a,b,x)=>{const t=cl((x-a)/(b-a));return t*t*(3-2*t)};
export const back=(x)=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
export const V=(x,y,z)=>new T.Vector3(x,y,z);
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// ---------- SDF
export const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
export const smax=(a,b,k)=>-smin(-a,-b,k);
export const ell=(x,y,z,cx,cy,cz,rx,ry,rz)=>{x-=cx;y-=cy;z-=cz;const a=x/rx,b=y/ry,c=z/rz;const k0=Math.sqrt(a*a+b*b+c*c);const d=a/rx,e=b/ry,f=c/rz;const k1=Math.sqrt(d*d+e*e+f*f);return k1<1e-6?-Math.min(rx,ry,rz):k0*(k0-1)/k1};
export const cap=(x,y,z,ax,ay,az,bx,by,bz,r1,r2=r1)=>{const px=x-ax,py=y-ay,pz=z-az,dx=bx-ax,dy=by-ay,dz=bz-az;const h=cl((px*dx+py*dy+pz*dz)/(dx*dx+dy*dy+dz*dz));return Math.hypot(px-dx*h,py-dy*h,pz-dz*h)-mix(r1,r2,h)};
export function sdfGeo(f,lo,hi,h,col){
  const nx=Math.ceil((hi[0]-lo[0])/h)+1,ny=Math.ceil((hi[1]-lo[1])/h)+1,nz=Math.ceil((hi[2]-lo[2])/h)+1;
  const g=new Float32Array(nx*ny*nz),I=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)g[I(i,j,k)]=f(lo[0]+i*h,lo[1]+j*h,lo[2]+k*h);
  const id=new Int32Array(nx*ny*nz).fill(-1),P=[],ix=[];
  const E=[[0,0,0,1,0,0],[0,1,0,1,1,0],[0,0,1,1,0,1],[0,1,1,1,1,1],[0,0,0,0,1,0],[1,0,0,1,1,0],[0,0,1,0,1,1],[1,0,1,1,1,1],[0,0,0,0,0,1],[1,0,0,1,0,1],[0,1,0,0,1,1],[1,1,0,1,1,1]];
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
    let n=0,X=0,Y=0,Z=0;
    for(const e of E){const a=g[I(i+e[0],j+e[1],k+e[2])],b=g[I(i+e[3],j+e[4],k+e[5])];if((a<0)!==(b<0)){const t=a/(a-b);X+=i+mix(e[0],e[3],t);Y+=j+mix(e[1],e[4],t);Z+=k+mix(e[2],e[5],t);n++}}
    if(n){id[I(i,j,k)]=P.length/3;P.push(lo[0]+X/n*h,lo[1]+Y/n*h,lo[2]+Z/n*h)}}
  const q=(a,b,c,d,fl)=>{if(a<0||b<0||c<0||d<0)return;fl?ix.push(a,b,c,a,c,d):ix.push(a,c,b,a,d,c)};
  for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const s=g[I(i,j,k)]<0;
    if(s!==(g[I(i+1,j,k)]<0))q(id[I(i,j-1,k-1)],id[I(i,j,k-1)],id[I(i,j,k)],id[I(i,j-1,k)],s);
    if(s!==(g[I(i,j+1,k)]<0))q(id[I(i-1,j,k-1)],id[I(i-1,j,k)],id[I(i,j,k)],id[I(i,j,k-1)],s);
    if(s!==(g[I(i,j,k+1)]<0))q(id[I(i-1,j-1,k)],id[I(i,j-1,k)],id[I(i,j,k)],id[I(i-1,j,k)],s)}
  const N=new Float32Array(P.length),C=col?new Float32Array(P.length):null,e=h*.35,c3=new T.Color();
  for(let v=0;v<P.length;v+=3){let x=P[v],y=P[v+1],z=P[v+2],a,b,c,l;
    for(let it=0;it<3;it++){a=f(x+e,y,z)-f(x-e,y,z);b=f(x,y+e,z)-f(x,y-e,z);c=f(x,y,z+e)-f(x,y,z-e);l=Math.hypot(a,b,c)||1;a/=l;b/=l;c/=l;if(it<2){const d=cl(f(x,y,z),-h*.5,h*.5);x-=a*d;y-=b*d;z-=c*d}}
    P[v]=x;P[v+1]=y;P[v+2]=z;N[v]=a;N[v+1]=b;N[v+2]=c;
    if(C){col(x,y,z,c3,a,b,c);C[v]=c3.r;C[v+1]=c3.g;C[v+2]=c3.b}}
  const G=new T.BufferGeometry();G.setAttribute('position',new T.Float32BufferAttribute(P,3));G.setAttribute('normal',new T.BufferAttribute(N,3));if(C)G.setAttribute('color',new T.BufferAttribute(C,3));G.setIndex(ix);return G}
// ---------- materials
export const addSD=(g,fn)=>{const p=g.attributes.position,a=new Float32Array(p.count*2);for(let i=0;i<p.count;i++){const q=fn(p.getX(i),p.getY(i),p.getZ(i));a[i*2]=q[0];a[i*2+1]=q[1]}g.setAttribute('sd',new T.BufferAttribute(a,2));return g};
export function sdMat(top,a,b,o={}){const {rim=.18,...r}=o;const m=new T.MeshStandardMaterial({color:top,roughness:.8,...r});m.onBeforeCompile=s=>{s.uniforms.cA={value:new T.Color(a)};s.uniforms.cB={value:new T.Color(b)};s.uniforms.rimC={value:new T.Color(0xffffff).multiplyScalar(rim)};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 sd;varying vec2 vSd;').replace('#include <begin_vertex>','#include <begin_vertex>\nvSd=sd;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform vec3 cA,cB,rimC;varying vec2 vSd;').replace('#include <color_fragment>','#include <color_fragment>\n{vec2 w=fwidth(vSd)*.8+1e-5;diffuseColor.rgb=mix(diffuseColor.rgb,cB,smoothstep(-w.y,w.y,vSd.y));diffuseColor.rgb=mix(diffuseColor.rgb,cA,smoothstep(-w.x,w.x,vSd.x));}').replace('#include <opaque_fragment>','outgoingLight+=rimC*(.35+diffuseColor.rgb)*pow(1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),2.6);\n#include <opaque_fragment>')};m.customProgramCacheKey=()=>'sdm';return m}
const PT={wood:1,floor:2,wall:3,cloth:4,grass:5,plaster:6,rug:7,path:8,none:9};
export const NT=(()=>{const n=128,d=new Uint8Array(n*n*4),r=rng(77);for(let i=0;i<d.length;i++)d[i]=r()*255;const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t})();
const NOI=`uniform sampler2D nT;float hh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float nn(vec3 x){vec2 i=floor(x.xy),f=x.xy-i;f=f*f*(3.-2.*f);float z=floor(x.z),g=x.z-z;g=g*g*(3.-2.*g);vec2 u=(i+f+.5+vec2(37.,17.)*z)/128.;vec4 a=texture2D(nT,u),b=texture2D(nT,u+vec2(37.,17.)/128.);return mix(a.x,b.x,g);}float fb(vec3 p){return nn(p)*.5+nn(p*2.1)*.32+nn(p*4.7)*.18;}`;
const PAT={1:`{vec3 q=wP*vec3(1.);float g=fb(vec3(q.x*2.2+q.z*2.2,q.y*22.+q.z*3.,q.z*2.));float r=sin((q.y*30.+q.z*18.+g*9.))*.5+.5;pv=mix(.74,1.12,g)*(1.-.12*r);pr=(g-.5)*.25;}`,
2:`{vec2 q=wP.xz;float w=.16;float row=floor(q.x/w);float zz=q.y+hh(vec3(row,3.,1.))*3.;float pl=floor(zz/1.5);float id=hh(vec3(row,pl,7.));vec2 f=vec2(fract(q.x/w),fract(zz/1.5));float g=fb(vec3(q.x*30.,q.y*2.2+id*20.,id*9.));float gap=smoothstep(.0,.035,f.x)*smoothstep(1.,.965,f.x)*smoothstep(0.,.004,f.y);pv=(.70+.34*id)*mix(.78,1.12,g)*mix(.45,1.,mix(1.,gap,smoothstep(.06,.012,fz)));pr=(g-.5)*.22-.12;}`,
3:`{vec2 q=abs(wN.x)>.5?wP.zy:wP.xy;vec2 c=q*vec2(2.6,1.9);c.x+=.5*mod(floor(c.y),2.);vec2 f=fract(c)-.5;f.x=abs(f.x);float d=length(f*vec2(1.7,1.));float a=atan(f.y,f.x);float m=smoothstep(.03,0.,abs(d-.33-.05*cos(a*6.)))+smoothstep(.02,0.,abs(d-.17-.05*cos(a*4.)))*.9+smoothstep(.07,.05,d);float st=smoothstep(.02,.0,abs(fract(q.x*2.6)-.5));pv=mix(1.,.88,clamp(m,0.,1.)*smoothstep(.05,.01,fz))*(.95+.1*fb(vec3(q*1.3,1.)));pr=-m*.12;}`,
4:`{float w=sin((wP.x+wP.z)*420.)*sin(wP.y*420.+wP.z*200.);float g=fb(wP*3.);pv=(.86+.26*g)*(1.+w*.05*smoothstep(.006,.001,fz));pr=.05;}`,
5:`{float a=fb(vec3(wP.xz*.35,1.)),b=fb(vec3(wP.xz*5.,2.)),c=nn(vec3(wP.x*60.,wP.z*60.,3.));pv=(.60+.42*a)*(.72+.5*b)*(1.-.32*c*smoothstep(.03,.004,fz));pt=vec3(1.04-.14*b,1.,.86+.1*a);pr=.1;}`,
6:`{pv=.93+.12*fb(wP*2.4);}`,
7:`{vec2 q=vUvR*2.-1.;float d=length(q);float a=atan(q.y,q.x);float k=smoothstep(.02,.0,abs(d-.93))+smoothstep(.02,.0,abs(d-.80));float p=smoothstep(.25,.75,sin(a*30.+4.*sin(d*40.))*sin(d*85.+2.*sin(a*12.)))*.55;float c=smoothstep(.30,.28,d+.03*cos(a*8.))*(.5+.5*step(.0,sin(a*16.)*sin(d*70.)));pt=mix(mix(vec3(.42,.10,.11),vec3(.10,.13,.24),step(.80,d)*step(d,.93)),vec3(.70,.56,.38),clamp(k+.45*p+c*.6,0.,1.));pv=(.8+.3*fb(wP*9.));pr=.2;}`,
8:`{pv=.72+.4*fb(vec3(wP.xz*3.,1.))+.14*(nn(vec3(wP.xz*38.,2.))-.5);}`};
export function mat(o={}){const {rim=.12,rimc=0xffffff,pt,...r}=o;const m=new T.MeshStandardMaterial({roughness:.75,...r});const P=PT[pt]??0;
  m.onBeforeCompile=s=>{s.uniforms.nT={value:NT};if(rim)s.uniforms.rimC={value:new T.Color(rimc).multiplyScalar(rim*.55)};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 wP;varying vec3 wN;varying vec2 vUvR;').replace('#include <begin_vertex>','#include <begin_vertex>\nwP=(modelMatrix*vec4(position,1.)).xyz;wN=normalize(mat3(modelMatrix)*normal);vUvR=uv;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 wP;varying vec3 wN;varying vec2 vUvR;'+(rim?'uniform vec3 rimC;':'')+NOI).replace('#include <color_fragment>','#include <color_fragment>\nfloat fz=length(fwidth(wP));float pv=1.,pr=0.;vec3 pt=vec3(1.);'+(P==9?'':PAT[P]??'{float g=fb(wP*4.);pv=.93+.13*g;pr=(g-.5)*.14;}')+(P==7?'diffuseColor.rgb=pt*pv;':'diffuseColor.rgb*=pt*pv;')).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+pr,.05,1.);');
   if(rim)s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','outgoingLight+=rimC*(.35+diffuseColor.rgb)*pow(1.-clamp(dot(normalize(normal),normalize(vViewPosition)),0.,1.),2.6);\n#include <opaque_fragment>')};m.customProgramCacheKey=()=>'rm'+(rim?1:0)+P;return m}
export const skinMat=()=>mat({vertexColors:true,roughness:.52,rim:.28,rimc:0xffa080});
export function tex(w,h,fn,rx=1,ry=1,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=4;return t}
export function mesh(g,m,x=0,y=0,z=0,cs=true){const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=cs;o.receiveShadow=true;return o}
const _b=new Map();
export function box(w,h,d,m,x=0,y=0,z=0,r=.012){const k=[w,h,d,r].join();let g=_b.get(k);if(!g){g=rbox(w,h,d,Math.min(r,w/2.01,h/2.01,d/2.01));_b.set(k,g)}return mesh(g,m,x,y,z)}
function rbox(w,h,d,r){const g=new T.BoxGeometry(w,h,d,4,4,4),p=g.attributes.position,n=g.attributes.normal,H=[w/2,h/2,d/2];
  const f=(v,i)=>{const u=v/H[i];if(Math.abs(u)>.99)return v;if(Math.abs(u)>.4)return Math.sign(u)*(H[i]-r);return 0};
  for(let i=0;i<p.count;i++){const a=[p.getX(i),p.getY(i),p.getZ(i)].map(f),q=a.map((v,j)=>cl(v,-H[j]+r,H[j]-r));let v=V(a[0]-q[0],a[1]-q[1],a[2]-q[2]);if(v.lengthSq()<1e-12)v=V(n.getX(i),n.getY(i),n.getZ(i));v.normalize();p.setXYZ(i,q[0]+v.x*r,q[1]+v.y*r,q[2]+v.z*r);n.setXYZ(i,v.x,v.y,v.z)}return g}
export const lathe=(pts,m,seg=40)=>mesh(new T.LatheGeometry(pts.map(p=>new T.Vector2(p[0],p[1])),seg),m);
export const cyl=(r1,r2,h,m,x=0,y=0,z=0,s=28)=>mesh(new T.CylinderGeometry(r1,r2,h,s),m,x,y,z);
export const sph=(r,m,x=0,y=0,z=0,s=24)=>mesh(new T.SphereGeometry(r,s,Math.ceil(s*.7)),m,x,y,z);
// tapered tube with updateable points
export class Tube{constructor(n,k,m){this.n=n;this.k=k;const g=new T.BufferGeometry();this.p=new Float32Array((n*k+2)*3);this.nn=new Float32Array((n*k+2)*3);g.setAttribute('position',new T.BufferAttribute(this.p,3));g.setAttribute('normal',new T.BufferAttribute(this.nn,3));const ix=[];
    for(let i=0;i<n-1;i++)for(let j=0;j<k;j++){const a=i*k+j,b=i*k+(j+1)%k;ix.push(a,b,a+k,b,b+k,a+k)}
    for(let j=0;j<k;j++){ix.push(n*k,(j+1)%k,j);const o=(n-1)*k;ix.push(n*k+1,o+j,o+(j+1)%k)}
    g.setIndex(ix);this.mesh=mesh(g,m);this.mesh.frustumCulled=false}
  set(pts,rad,flat=1,ref=null){const {n,k,p,nn}=this;let N=ref?ref.clone():V(0,0,1);const t=V(),B=V();
    for(let i=0;i<n;i++){t.subVectors(pts[Math.min(n-1,i+1)],pts[Math.max(0,i-1)]).normalize();N.addScaledVector(t,-N.dot(t));if(N.lengthSq()<1e-6)N.set(t.y,-t.x,.01);N.normalize();B.crossVectors(t,N);const r=rad[i];
      for(let j=0;j<k;j++){const a=j/k*Math.PI*2,c=Math.cos(a),s=Math.sin(a),q=(i*k+j)*3;const nx=N.x*c*flat+B.x*s,ny=N.y*c*flat+B.y*s,nz=N.z*c*flat+B.z*s;p[q]=pts[i].x+nx*r;p[q+1]=pts[i].y+ny*r;p[q+2]=pts[i].z+nz*r;const mx=N.x*c+B.x*s*flat,my=N.y*c+B.y*s*flat,mz=N.z*c+B.z*s*flat,l=Math.hypot(mx,my,mz)||1;nn[q]=mx/l;nn[q+1]=my/l;nn[q+2]=mz/l}
      if(i==0||i==n-1){const q=(n*k+(i?1:0))*3,s=i?1:-1;p[q]=pts[i].x;p[q+1]=pts[i].y;p[q+2]=pts[i].z;nn[q]=t.x*s;nn[q+1]=t.y*s;nn[q+2]=t.z*s}}
    const g=this.mesh.geometry;g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true;return this}}
export function tube(pts,r0,r1,m,n=16,k=8,flat=1){const c=new T.CatmullRomCurve3(pts),P=[],R=[];for(let i=0;i<n;i++){P.push(c.getPoint(i/(n-1)));R.push(typeof r0=='function'?r0(i/(n-1)):mix(r0,r1,i/(n-1)))}return new Tube(n,k,m).set(P,R,flat).mesh}
// ---------- post
const vs='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post{constructor(r,w,h){this.r=r;this.w=w;this.h=h;const o={type:T.HalfFloatType};
    this.a=new T.WebGLRenderTarget(w,h,{...o,samples:4,depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType)});
    this.ao=new T.WebGLRenderTarget(w>>1,h>>1,o);this.ao2=new T.WebGLRenderTarget(w>>1,h>>1,o);this.d=new T.WebGLRenderTarget(w>>1,h>>1,o);this.d2=new T.WebGLRenderTarget(w>>1,h>>1,o);this.b1=new T.WebGLRenderTarget(w>>3,h>>3,o);this.b2=new T.WebGLRenderTarget(w>>3,h>>3,o);
    this.cam=new T.OrthographicCamera(-1,1,1,-1,0,1);this.q=new T.Mesh(new T.PlaneGeometry(2,2));this.q.frustumCulled=false;this.s=new T.Scene();this.s.add(this.q);
    this.U={c:{value:null},z:{value:this.a.depthTexture},aoT:{value:null},dT:{value:null},bT:{value:null},nf:{value:new T.Vector2()},pr:{value:new T.Vector2()},px:{value:new T.Vector2(1/w,1/h)},foc:{value:3},ap:{value:.02},dir:{value:new T.Vector2()},fade:{value:1},warm:{value:0},mb:{value:0},gT:{value:new T.Vector3(1,1,1)},gL:{value:new T.Vector3(0,0,0)},gP:{value:new T.Vector4(1,1.15,1,0)},vig:{value:.3},tm:{value:0}};
    const S=f=>new T.ShaderMaterial({uniforms:this.U,vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:'varying vec2 u;uniform sampler2D c,z,aoT,dT,bT;uniform vec2 nf,pr,px,dir;uniform float foc,ap,fade,warm,mb,vig,tm;uniform vec3 gT,gL;uniform vec4 gP;float L(vec2 q){float d=texture2D(z,q).x;return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}vec3 P(vec2 q){float l=L(q);return vec3((q*2.-1.)*pr*l,-l);}float coc(float l){return clamp(abs(l-foc)/l*ap,0.,1.);}\n'+f});
    this.mAO=S(`float h(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec3 p=P(u);if(-p.z>40.){gl_FragColor=vec4(1.);return;}vec2 e=px*1.5;vec3 a=P(u+vec2(e.x,0.))-p,b=p-P(u-vec2(e.x,0.)),c1=P(u+vec2(0.,e.y))-p,d=p-P(u-vec2(0.,e.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c1.z)<abs(d.z)?c1:d));
float o=0.,R=.16+.02*-p.z;float r0=R/(-p.z)/pr.y*.5;float t=h(gl_FragCoord.xy)*6.283;for(int i=0;i<12;i++){float f=(float(i)+.5)/12.;float g=t+float(i)*2.4;vec2 s=vec2(cos(g)*px.x/px.y,sin(g))*r0*sqrt(f)*1.2;vec3 v=P(u+s)-p;float l=length(v)+1e-4;o+=max(dot(v/l,n)-.12,0.)*smoothstep(R*1.6,R*.3,l);}
gl_FragColor=vec4(vec3(clamp(1.-o/12.*1.75,0.,1.)),1.);}`);
    this.mAB=S(`void main(){float l=L(u),s=0.,w=0.;for(int x=-3;x<=3;x++)for(int y=-3;y<=3;y++){vec2 q=u+vec2(x,y)*px*2.;float k=exp(-abs(L(q)-l)*14./l);s+=texture2D(aoT,q).x*k;w+=k;}gl_FragColor=vec4(s/w);}`);
    this.mD=S(`void main(){float l=L(u);float c0=coc(l);vec3 s=texture2D(c,u).rgb*.05;float w=.05;for(int i=0;i<28;i++){float f=sqrt((float(i)+.5)/28.);float a=float(i)*2.39996;vec2 q=u+vec2(cos(a)*px.x/px.y,sin(a))*f*.0125;float lq=L(q);float k=coc(lq);k=lq>l-.2?k:k;float ww=smoothstep(f-.25,f+.1,max(k,.0))*(.05+k);s+=min(texture2D(c,q).rgb,vec3(6.))*ww;w+=ww;}gl_FragColor=vec4(s/w,c0);}`);
    this.mD2=S(`void main(){vec4 a=vec4(0.);float w=0.;float c0=texture2D(dT,u).a;for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++){vec2 o=vec2(x,y);float k=exp(-dot(o,o)*.32);vec4 t=texture2D(dT,u+o*px*4.2*clamp(c0*1.6,.12,1.));k*=smoothstep(0.,.25,t.a)+.02;a+=t*k;w+=k;}a/=w;gl_FragColor=vec4(a.rgb,c0);}`);
    this.mB=S(`void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);vec3 a=texture2D(c,u+dir*float(i)).rgb;if(dir.y==0.)a=max(min(a,vec3(5.))-1.05,0.);s+=a*k;w+=k;}gl_FragColor=vec4(s/w,1.);}`);
    this.mF=S(`vec3 aces(vec3 x){x*=.85;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec3 s=texture2D(c,u).rgb;if(mb>.001){vec3 q=vec3(0.);for(int i=-8;i<=8;i++)q+=min(texture2D(c,vec2(clamp(u.x+float(i)/8.*mb,0.,1.),u.y)).rgb,vec3(4.));s=q/17.;}float a=mix(texture2D(aoT,u).x,1.,step(.001,mb));vec4 d=texture2D(dT,u);float k=smoothstep(.1,.45,coc(L(u)));{float ka=k*2.,kw=2.;for(int i=0;i<12;i++){float a=float(i)*2.39996,r=.8+float(i)*.17;float q=smoothstep(.1,.45,coc(L(u+vec2(cos(a),sin(a))*r*px)));ka+=q;kw+=1.;}k=min(k,ka/kw);}vec3 o=mix(s,mb>.001?s:d.rgb,k)*mix(vec3(1.),vec3(a)*vec3(1.,.97,.95)+vec3(.0,.012,.02)*(1.-a),.9);o+=texture2D(bT,u).rgb*.4;
o=aces(o*gP.x*gT);float lu=dot(o,vec3(.3,.59,.11));o=mix(vec3(lu),o,gP.y);o=mix(o,lu*vec3(1.12,.96,.76)+vec3(.03,.02,0.),gP.w);o=max(o,0.);o=pow(o,vec3(.95,.97,.94)*gP.z);o+=gL*(1.-lu)*(1.-lu);vec2 v=(u-.5)*vec2(1.05,1.);o*=1.-dot(v,v)*vig;o=clamp(o,0.,1.);o=pow(o,vec3(1./2.2));gl_FragColor=vec4(fade>1.?mix(o,vec3(1.),fade-1.):o*fade,1.);}`);}
  pass(m,t){this.q.material=m;this.r.setRenderTarget(t);this.r.render(this.s,this.cam)}
  render(sc,cam,foc,ap,fade=1,warm=0){const U=this.U,r=this.r;U.nf.value.set(cam.near,cam.far);const th=Math.tan(cam.fov*Math.PI/360);U.pr.value.set(th*cam.aspect,th);U.foc.value=foc;U.ap.value=ap;U.fade.value=fade;U.warm.value=warm;
    r.setRenderTarget(this.a);r.render(sc,cam);U.c.value=this.a.texture;this.pass(this.mAO,this.ao);U.aoT.value=this.ao.texture;this.pass(this.mAB,this.ao2);U.aoT.value=this.ao2.texture;this.pass(this.mD,this.d);U.dT.value=this.d.texture;this.pass(this.mD2,this.d2);U.dT.value=this.d2.texture;
    U.dir.value.set(8/this.w,0);this.pass(this.mB,this.b1);U.c.value=this.b1.texture;U.dir.value.set(0,8/this.h);this.pass(this.mB,this.b2);U.bT.value=this.b2.texture;U.c.value=this.a.texture;this.pass(this.mF,null)}}

import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
// bakes a static group into one mesh per material (few draw calls)
export function merge(root,skip=()=>false){root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),B=new Map(),keep=[];
  const walk=(o,hid)=>{if(!o.visible)return;if(skip(o)){keep.push(o);return}if(o.isMesh&&!Array.isArray(o.material)&&!o.isReflector){const at=Object.keys(o.geometry.attributes).sort().join(),k=o.material.uuid+at+(o.castShadow?1:0)+(o.receiveShadow?1:0);if(!B.has(k))B.set(k,{m:o.material,g:[],c:o.castShadow,r:o.receiveShadow});let g=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();const M=new T.Matrix4().multiplyMatrices(inv,o.matrixWorld);g.applyMatrix4(M);if(M.determinant()<0){for(const n in g.attributes){const a=g.attributes[n],s=a.itemSize,x=a.array;for(let i=0;i<a.count;i+=3)for(let j=0;j<s;j++){const p=(i+1)*s+j,q=(i+2)*s+j,t=x[p];x[p]=x[q];x[q]=t}}}B.get(k).g.push(g)}else if(o.isMesh){keep.push(o);return}for(const c of o.children)walk(c)};
  for(const c of [...root.children])walk(c);const out=new T.Group();for(const k of keep){const M=k.matrixWorld.clone().premultiply(inv);M.decompose(k.position,k.quaternion,k.scale);out.add(k)}
  for(const b of B.values()){const g=b.g.length>1?mergeGeometries(b.g,false):b.g[0];if(!g)continue;const q=new T.Mesh(g,b.m);q.castShadow=b.c;q.receiveShadow=b.r;out.add(q)}out.userData=root.userData;return out}

const _cm=new Map();export function cmat(o={}){if(o.map||o.normalMap)return mat(o);const k=JSON.stringify(o);if(!_cm.has(k))_cm.set(k,mat(o));return _cm.get(k)}
