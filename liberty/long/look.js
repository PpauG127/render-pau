// Aspecto: materiales con grano, luz ambiental, sombras suaves, oclusión, profundidad de campo y tono de película
import * as THREE from 'three';
const NOISE = `varying vec3 vOb; float hh(vec3 p){p=fract(p*.3183099+vec3(.1,.2,.3));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
const mat3 RT=mat3(.62,.55,-.56,-.31,.83,.47,.72,-.12,.68);
float oct(vec3 p,float f,float w){float k=w*f;if(k>.8)return 0.;vec3 q=RT*p*f;return (vn(q)*.6+vn(RT*q*1.93+3.7)*.4-.5)*smoothstep(.8,.25,k);}`;
export function grain(m, amt = .12, cloth = 0, brick = 0) {
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOb;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvec3 oS=vec3(length(modelMatrix[0].xyz),length(modelMatrix[1].xyz),length(modelMatrix[2].xyz));\n#ifdef USE_INSTANCING\noS*=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));\n#endif\nvOb=position*oS;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + NOISE).replace('#include <color_fragment>', `#include <color_fragment>
      {vec3 dx=fwidth(vOb);float w=max(dx.x,max(dx.y,dx.z));float n=oct(vOb,.09,w)*1.1+oct(vOb+7.,.8,w)*.9+oct(vOb+3.,7.,w)*.8+oct(vOb,38.,w)*.55;diffuseColor.rgb*=1.+${amt.toFixed(3)}*n*2.;${cloth ? `float th=sin(vOb.x*620.)*sin(vOb.y*620.)*smoothstep(.0026,.0009,w);diffuseColor.rgb*=1.+${cloth.toFixed(3)}*th;` : ''}${brick ? `{float bh=${brick.toFixed(2)};vec3 nb=normalize(cross(dFdx(vOb),dFdy(vOb)));float ux=abs(nb.x)>abs(nb.z)?vOb.z:vOb.x;float ry=vOb.y/bh,row=floor(ry);float cx=ux/(bh*1.9)+.5*mod(row,2.);vec2 fr=vec2(fract(cx)*1.9,fract(ry))*bh;vec2 dd=min(fr,vec2(bh*1.9,bh)-fr);float dm=abs(nb.y)>.7?9.:min(dd.x,dd.y);float lw=max(.035,w*.9);float jn=1.-smoothstep(lw*.4,lw*1.3,dm);diffuseColor.rgb*=(1.+(hh(vec3(floor(cx)+.5,row+.5,2.))-.5)*.16)*(1.-.34*jn*smoothstep(.35,.06,w));}` : ''}}`);
  }; m.customProgramCacheKey = () => 'g' + amt + '_' + cloth + '_' + brick; return m;
}
export const std = (o, amt, cloth, brick) => grain(new THREE.MeshStandardMaterial({ roughness: .82, metalness: 0, envMapIntensity: 1, ...o }), amt, cloth, brick);
export class Look {
  constructor(R, W, H) {
    this.R = R; this.W = W; this.H = H; const d = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
    this.A = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4, depthTexture: d }); const h = (w, q, t = THREE.UnsignedByteType) => new THREE.WebGLRenderTarget(w, q, { type: t, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    const w2 = W >> 1, h2 = H >> 1; this.o1 = h(w2, h2); this.o2 = h(w2, h2); this.b1 = h(w2, h2, THREE.HalfFloatType); this.b2 = h(w2, h2, THREE.HalfFloatType); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.S = new THREE.Scene(); this.S.add(this.q); this.q.frustumCulled = false;
    const V = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', LZ = 'uniform float n,f;uniform sampler2D D;float lz(vec2 u){float z=texture2D(D,u).x;return n*f/(f-z*(f-n));}';
    const M = (fs, un) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: 'varying vec2 u;' + fs, uniforms: un, depthTest: false, depthWrite: false, toneMapped: false });
    const U = v => ({ value: v }); this.U = { n: U(.1), f: U(100), D: U(d), px: U(new THREE.Vector2(1 / W, 1 / H)), tan: U(new THREE.Vector2()), rad: U(.3), foc: U(5), dof: U(0) };
    this.ao = M(LZ + `uniform vec2 tan,px;uniform float rad;vec3 P(vec2 q){float z=lz(q);return vec3((q*2.-1.)*tan*z,-z);}
      void main(){vec3 p=P(u);if(-p.z>f*.9){gl_FragColor=vec4(1);return;}vec3 r=P(u+vec2(px.x*2.,0)),l=P(u-vec2(px.x*2.,0)),t=P(u+vec2(0,px.y*2.)),b=P(u-vec2(0,px.y*2.));vec3 dx=abs(r.z-p.z)<abs(p.z-l.z)?r-p:p-l,dy=abs(t.z-p.z)<abs(p.z-b.z)?t-p:p-b;vec3 N=normalize(cross(dx,dy));float R=rad;float sr=clamp(R/(-p.z*tan.y),.004,.22);float a0=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283,o=0.;
      for(int i=0;i<14;i++){float k=(float(i)+.5)/14.;float a=a0+float(i)*2.4;vec2 q=u+vec2(cos(a)*tan.y/tan.x,sin(a))*sr*k*.5;vec3 v=P(q)-p;float d=dot(v,v);o+=max(0.,dot(v,N)-.02*R)*max(0.,1.-d/(R*R))/(sqrt(d)*.9+.05*R);}
      gl_FragColor=vec4(vec3(clamp(1.-o/14.*2.6,0.,1.)),1.);}`, this.U);
    this.bl = M(LZ + `uniform sampler2D T;uniform vec2 dir;void main(){float z=lz(u),s=0.,w=0.;for(int i=-4;i<=4;i++){vec2 q=u+dir*float(i);float k=exp(-float(i*i)*.09)*max(0.,1.-abs(lz(q)-z)/(z*.03+.02));s+=texture2D(T,q).x*k;w+=k;}gl_FragColor=vec4(vec3(s/max(w,1e-4)),1.);}`, { ...this.U, T: U(null), dir: U(new THREE.Vector2()) });
    const COC = 'uniform float foc,dof;float coc(float z){return dof*clamp((z-foc*1.12)/(foc*1.6),0.,1.);}';
    this.dn = M(LZ + COC + `uniform sampler2D T;void main(){float z=lz(u);vec3 c=min(texture2D(T,u).rgb,vec3(6.));gl_FragColor=vec4(c,coc(z));}`, { ...this.U, T: U(this.A.texture) });
    this.bk = M(`uniform sampler2D T;uniform vec2 px;void main(){vec4 c0=texture2D(T,u);vec3 s=c0.rgb*.2;float w=.2;for(int i=0;i<30;i++){float r=sqrt((float(i)+.5)/30.),a=float(i)*2.39996;vec4 c=texture2D(T,u+vec2(cos(a),sin(a))*r*px*22.*max(c0.a,.02));float k=c.a+.001;s+=c.rgb*k;w+=k;}gl_FragColor=vec4(s/w,c0.a);}`, { T: U(null), px: this.U.px });
    this.fin = M(LZ + COC + `uniform sampler2D T,O,B;uniform float exp0,aoK;vec3 tone(vec3 c){float l=max(dot(c,vec3(.2126,.7152,.0722)),1e-4),m=l*(1.+l/7.5)/(1.+l*.62);vec3 r=c*m/l;float x=max(r.r,max(r.g,r.b));if(x>1.)r=mix(r,vec3(1.),clamp((x-1.)*.5,0.,.7));return r;}
      void main(){float z=lz(u);vec3 c=texture2D(T,u).rgb;float k=coc(z);vec3 b=texture2D(B,u).rgb;c=mix(c,b,smoothstep(.02,.22,k));float a=mix(1.,texture2D(O,u).x,aoK);c*=mix(vec3(a*a*.9+a*.1,a,a)*1.,vec3(a),.6);c=tone(c*exp0);c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,1.06);c=clamp(c,0.,1.);c=c*c*(3.-2.*c)*.22+c*.78;vec2 q=u-.5;c*=1.-dot(q,q)*.22;gl_FragColor=vec4(pow(c,vec3(1./2.2)),1.);}`, { ...this.U, T: U(this.A.texture), O: U(this.o1.texture), B: U(this.b2.texture), exp0: U(1), aoK: U(.85) });
  }
  pass(m, t) { this.q.material = m; this.R.setRenderTarget(t); this.R.render(this.S, this.cam); }
  render(S, cam, o = {}) {
    const R = this.R, U = this.U; R.setRenderTarget(this.A); R.render(S, cam); U.n.value = cam.near; U.f.value = cam.far; const t = Math.tan(cam.fov * Math.PI / 360); U.tan.value.set(t * cam.aspect, t); U.foc.value = o.foc ?? 5; U.dof.value = o.dof ?? 0; U.rad.value = o.rad ?? .3;
    const sm = R.shadowMap.enabled; R.shadowMap.autoUpdate = false; this.pass(this.ao, this.o1); for (const [a, b, d] of [[this.o1, this.o2, [1 / this.W * 2, 0]], [this.o2, this.o1, [0, 1 / this.H * 2]]]) { this.bl.uniforms.T.value = a.texture; this.bl.uniforms.dir.value.set(...d); this.pass(this.bl, b); }
    if (U.dof.value > 0) { this.pass(this.dn, this.b1); this.bk.uniforms.T.value = this.b1.texture; this.pass(this.bk, this.b2); } this.fin.uniforms.exp0.value = o.exp ?? 1; this.pass(this.fin, null); R.shadowMap.autoUpdate = true;
  }
}
