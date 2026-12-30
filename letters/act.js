// Actuacion: muelles, captura de movimiento (CMU, mocap.cs.cmu.edu), pasos plantados, mirada y parpadeo.
import {V,cl,mix,ss} from './core.js';import MI from './mocap.json';
let MB=null;export const loadMo=async()=>{const x=new XMLHttpRequest();await new Promise((ok,no)=>{x.open('GET','mocap.bin');x.responseType='arraybuffer';x.onload=ok;x.onerror=no;x.send()});MB=new Int16Array(x.response)};
const hash=(a,b=0)=>{let h=(a*374761393+b*668265263)|0;h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296};
const NC=36;const clip=(n,t,out)=>{const c=MI[n],f=((t*30)%c.n+c.n)%c.n,i=f|0,j=(i+1)%c.n,k=f-i,a=(c.o+i)*NC,b=(c.o+j)*NC;for(let q=0;q<NC;q++)out[q]=(MB[a+q]*(1-k)+MB[b+q]*k)/8000;return out};
const sl=(x,m)=>m*Math.tanh(x/m);const wr=a=>Math.atan2(Math.sin(a),Math.cos(a));
class Sp{constructor(n,w,z=1){this.x=new Float64Array(n);this.v=new Float64Array(n);this.w=w;this.z=z;this.n=n;this.i=0}
  step(t,dt,w=this.w){if(!this.i){for(let k=0;k<this.n;k++)this.x[k]=t[k];this.i=1;return this.x}for(let k=0;k<this.n;k++){this.v[k]+=(w*w*(t[k]-this.x[k])-2*this.z*w*this.v[k])*dt;this.x[k]+=this.v[k]*dt}return this.x}}
const TALK={soft:['talkA','teach','talkB'],hot:['angA','angC','angB'],joy:['talkB','talkA','teach'],low:['talkA','sad','talkA']};
const EMO={angry:'hot',determined:'hot',suspicious:'soft',shock:'joy',happy:'joy',laugh:'joy',mischief:'joy',proud:'joy',sad:'low',cry:'low',tender:'low',wistful:'low',love:'low',worry:'low',scared:'low'};
const FL=[['x','z','y','ry','sit','lean','side'],['pO',3],['pR',3],['cR',3],['hR',3],['hy','hp','hr','gx','gy'],['L',3],['R',3],['Ly',3],['Ry',3],['Lz',3],['Rz',3],['yw',2],['mL',13],['mR',13],['fL',5],['fR',5],['F',12],['sk',3],['fc',9],['v',5],['open','rn']].flatMap(a=>typeof a[1]=='number'?[a]:a.map(k=>[k,1]));
let W=0;const LAY=FL.map(([k,n])=>{const o=W;W+=n;return[k,n,o]});
const HZ=48,DT=1/HZ;
export class Sim{
  // tg(t): estado y objetivos en t. o: {male,seed,s,e,floor(x,z)}
  constructor(o,tg){const warm=o.warm??1.4;this.t0=Math.floor((o.s-warm)*24)/24;const N=Math.ceil((o.e+.15-this.t0)*24)+2;this.N=N;const D=this.D=new Float32Array(N*W);const sd=o.seed??0,male=o.male;
    const ry=new Sp(1,7),pose=new Sp(6,o.slowArm?6:8.2,.86),ori=new Sp(12,8.5,.95),yw=new Sp(2,6),mk=new Sp(2,4.6),fin=new Sp(10,9),talk=new Sp(1,4.2),emo=new Sp(3,3),head=new Sp(3,6.2,.95),eye=new Sp(2,34,.9),tor=new Sp(1,2.8),fc=new Sp(9,8.5),en=new Sp(1,11),wt=new Sp(2,5.2),gait=new Sp(3,9),skw=new Sp(3,5.5,.55),amp=new Sp(1,4),lean=new Sp(2,5),vel=new Sp(2,14),rnS=new Sp(1,8),lzS=new Sp(1,8);
    const a0=tg(this.t0);const dir=a0.ry;let ryA=dir;const hw=(male?.105:.088)*(o.k??1);const asym=hash(sd,5)>.5?1:-1;const home=(st,yaw,s,mv)=>{const w=hw*(mv?.62:1),f=(mv?0:(s==asym?.035:-.03));const c=Math.cos(yaw),n=Math.sin(yaw);return{x:st.x+c*s*w+n*f,z:st.z-n*s*w+c*f,yaw:yaw+s*(mv?.05:.16)}};
    const feet=[1,-1].map(s=>{const h=home(a0,dir,s,0);return{s,...h,p:0,l:0,sw:null}});let pre=null,last=-1,tl=-9,nblink=this.t0+.4+2*hash(sd,1),bl=-9,dbl=0,nb=0,ga=[0,0],nsac=this.t0,sac=[0,0],av=[0,0],nav=this.t0+1+2*hash(sd,2),avE=0,yp=null,tk0=-9,wasT=0,ci=0;
    const A=new Float64Array(NC),B=new Float64Array(NC),I=['idleA','idleB','idleC'][(sd+ (o.k2??0))%2],ioff=hash(sd,3)*40;let toff=hash(sd,4)*9,tn='talkA',tp='talkA',tx=1,tof0=toff;
    const S=N*2;for(let i=0;i<S;i++){const t=this.t0+i*DT;const q=tg(t);
      // giro y velocidad
      let d=wr(q.ry-ryA);ryA+=d;const yaw=ry.step([ryA],DT)[0];const q2=tg(t+.04);const v=vel.step([(q2.x-q.x)/.04,(q2.z-q.z)/.04],DT);const sp=Math.hypot(v[0],v[1]);const run=(q.run&&sp>1.5)||sp>2.1;const rv=rnS.step([run?1:0],DT)[0],lz1=lzS.step([Math.max(run?1:0,ss(1.0,1.45,sp))],DT)[0];const mv=sp>.16;
      // pies
      const dur=run?.27:cl(.47-.09*sp,.33,.47),dbs=run?0:cl(.24-.12*sp,.06,.2);const busy=feet.find(f=>f.sw);
      const late=mv&&feet.some(f=>!f.sw&&Math.hypot(f.x-q.x,f.z-q.z)>(run?.62:.44));if((!busy&&(t-tl>=(mv?dbs:.10)||late))&&!o.noStep){let f=null;const ah=dur+(mv?(dur+dbs)*.55:0);const st=tg(t+ah);if(mv){f=late?feet.slice().sort((p,r)=>Math.hypot(r.x-q.x,r.z-q.z)-Math.hypot(p.x-q.x,p.z-q.z))[0]:feet.find(k=>k.s!=last)}else{let be=.055;for(const k of feet){const h=home(q,yaw,k.s,0),e=Math.hypot(k.x-h.x,k.z-h.z)+Math.abs(wr(k.yaw-h.yaw))*.16;if(e>be){be=e;f=k}}}
        if(f){const yf=mv?wr(st.ry-yaw)+yaw:yaw+wr(q.ry-yaw);const h=home(mv?st:q,yf,f.s,mv);f.sw={t,x:f.x,z:f.z,yaw:f.yaw,to:h,d:mv?dur:.40,h:run?.13:mv?.045+.02*sp:.028,mv:mv?1:.45};last=f.s}}
      for(const f of feet){f.p*=.86;f.l=0;if(f.sw){const w=f.sw,u=cl((t-w.t)/w.d);const e=u*u*(3-2*u),e2=mix(e,1-(1-u)*(1-u),.25);f.x=mix(w.x,w.to.x,e2);f.z=mix(w.z,w.to.z,e2);f.yaw=w.yaw+wr(w.to.yaw-w.yaw)*e;f.l=w.h*Math.pow(Math.sin(Math.PI*u),1.3);f.p=w.mv*(.62*ss(0,.18,u)*(1-ss(.2,.62,u))-.24*ss(.55,.86,u)*(1-ss(.94,1,u)));if(u>=1){f.sw=null;tl=t}}}
      const c=Math.cos(yaw),n=Math.sin(yaw);const lf=f=>[c*(f.x-q.x)-n*(f.z-q.z),n*(f.x-q.x)+c*(f.z-q.z)];const l0=lf(feet[0]),l1=lf(feet[1]);const df=l0[1]-l1[1];const sf=feet[0].sw?1:feet[1].sw?0:.5;
      const g=gait.step([feet[0].sw?-.5:feet[1].sw?.5:0,df,mv?1:0],DT,run?14:9);
      // capas de captura
      const T=talk.step([q.sp],DT)[0];if(q.sp&&!wasT){const set=TALK[EMO[q.mood]??'soft'];tp=tn;tn=set[(ci+++sd)%set.length];tx=0;tof0=toff;toff=hash(sd,40+ci)*11}wasT=q.sp;tx=Math.min(1,tx+DT*2.2);
      clip(I,t*.92+ioff,A);clip(tn,t*(tn[0]=='a'?.82:.95)+toff,B);if(tx<1){const C2=clip(tp,t*(tp[0]=='a'?.82:.95)+tof0,new Float64Array(NC));const k=ss(0,1,tx);for(let j=0;j<NC;j++)B[j]=mix(C2[j],B[j],k)}
      const am=amp.step([q.amp??1],DT)[0];const M=j=>mix(A[j],B[j],T);const still=1-.6*g[2];
      const pO=[sl(M(0),.05)*am*still*.8,0,sl(M(2),.04)*am*still*.6];const w=wt.step([(sf-.5)*2,0],DT);pO[0]+=w[0]*hw*.42*(mv?.8:1)+hash(sd,9)*0;pO[1]=-.008-.004*g[2]-.05*Math.tanh(7.2*g[1]*g[1]);
      const pR=[sl(M(3),.06)*am*.5,sl(M(4),.12)*am*.45-g[1]*.22,sl(M(5),.06)*am*.6+w[0]*.045*g[2]];
      const br=Math.sin(t*(1.45+.3*hash(sd,6))+sd)*.5+.5;const E=en.step([q.env],DT)[0];
      const cR=[sl(M(6),.13)*am*(.5+.3*T)-.012*br+.02*E*T,sl(M(7),.22)*am*(.4+.35*T)+g[1]*.20,sl(M(8),.09)*am*.7-w[0]*.03*g[2]];
      const hR=[sl(M(9),.16)*am*(.35+.5*T),sl(M(10),.10)*am*.5,sl(M(11),.12)*am*(.5+.3*T)];
      // mirada: ojos primero, cabeza despues
      if(t>nav){if(avE>t-1){av=[0,0];nav=t+(q.sp?1.3+2.2*hash(sd,70+i):3+4*hash(sd,71+i));avE=0}else{const on=q.sp?1:.5;const a=hash(sd,80+i)>.5?1:-1;av=[a*(.16+.2*hash(sd,81+i))*on,(-.12+.2*hash(sd,82+i))*on];nav=t+.45+.5*hash(sd,83+i);avE=t+9}}
      if(t>nsac){nsac=t+.35+1.1*hash(sd,90+i);sac=[(hash(sd,91+i)-.5)*.10,(hash(sd,92+i)-.5)*.07]}
      const fix=q.fix?0:1;const Y=wr(q.ly-(yaw))+av[0]*fix,Pc=q.lp+av[1]*fix;const Yc=cl(Y,-1.45,1.45);const hd=head.step([Yc*.78,Pc*.62,q.hr+(.022*Math.sin(t*.7+sd*1.7))],DT);const gz=eye.step([cl((Yc-hd[0])/.62,-.85,.85)+sac[0],cl((Pc-hd[1])/.55,-.8,.8)+sac[1]],DT);const ty=tor.step([Yc*.20],DT)[0];cR[1]+=ty;
      // parpadeo
      if(yp!=null&&Math.abs(wr(Y-yp))>.30&&t-bl>.8){bl=t}yp=yp==null?Y:yp+(Y-yp)*.2;if(t>nblink){bl=t;const h=hash(sd,100+(++nb));nblink=t+(h<.16?.32:1.7+3.6*h)*(q.mood=='cry'?.6:1)}
      const bu=t-bl;const bk=bu<0?0:bu<.07?ss(0,.07,bu):1-ss(.09,.26,bu);
      const F=fc.step(q.face,DT);
      // brazos
      {const T6=[...q.L,...q.R];if(!pre)pre=T6;const kr=1-Math.exp(-DT*(q.quick?20:13));for(let j=0;j<6;j++)pre[j]+=(T6[j]-pre[j])*kr}const ps=pose.step(pre,DT,q.quick?12:9),ov=ori.step([...q.Ly,...q.Ry,...q.Lz,...q.Rz],DT),yk=yw.step(q.yw,DT);const K=mk.step([mix(q.kL[0],q.kL[1],T),mix(q.kR[0],q.kR[1],T)],DT);const fi=fin.step([...q.fL,...q.fR],DT);
      const arm=(o0,s,k)=>{const r=[];for(let j=0;j<12;j++)r.push(M(o0+j));const th=(s>0?-1:1)*g[1]*mix(1.05,1.7,rv)*(1-.6*T);const cs=Math.cos(th),sn=Math.sin(th);const yy=r[1],zz=r[2];r[1]=yy*cs+zz*sn;r[2]=zz*cs-yy*sn;r[1]+=.30*rv*g[2];r[2]+=.28*rv*g[2];r[0]+=s*.045;return[...r,k]};
      const mL=arm(12,1,K[0]),mR=arm(24,-1,K[1]);
      // manos en pose: respiran y acompanan la voz
      const bt=T*(1-K[0]);const LL=[ps[0]+sl(M(12)-M(24),.3)*0,ps[1]+.004*br+.018*E*T,ps[2]+.012*E*T],RR=[ps[3],ps[4]+.004*br+.018*E*T,ps[5]+.012*E*T];
      for(let j=0;j<5;j++){const nz=.05*Math.sin(t*(1.1+.2*j)+sd+j);fi[j]+=0;}
      const loc=c*v[0]-n*v[1],lz=n*v[0]+c*v[1];const sk=skw.step([cl(-loc*.085,-.12,.12),cl(-lz*.085,-.15,.15),Math.abs(g[1])],DT);const le=lean.step([(q.lean||0)+(run?.12:.035*g[2]),(q.side||0)],DT);
      if(i%2==0){const b=(i/2)*W;const fl=o.floor;const FF=[];for(const [f,l] of[[feet[0],l0],[feet[1],l1]]){const fy=(fl?fl(f.x,f.z):0)-(q.y||0);FF.push(l[0],f.l+(o.floor?fy:0),l[1],wr(f.yaw-yaw),f.p,0)}
        const P={x:q.x,z:q.z,y:q.y||0,ry:yaw,sit:q.sit,lean:le[0]+.012*E,side:le[1],pO,pR,cR,hR,hy:hd[0],hp:-hd[1],hr:hd[2],gx:gz[0],gy:gz[1],L:LL,R:RR,Ly:ov.slice(0,3),Ry:ov.slice(3,6),Lz:ov.slice(6,9),Rz:ov.slice(9,12),yw:yk,mL,mR,fL:fi.slice(0,5),fR:fi.slice(5,10),F:FF,sk,fc:F,v:q.v,open:1-bk,rn:lz1};
        for(const [k,m,o1] of LAY){const x=P[k];if(m==1)D[b+o1]=x;else for(let j=0;j<m;j++)D[b+o1+j]=x[j]}}}}
  at(t){const f=cl((t-this.t0)*24,0,this.N-1.001),i=f|0,k=f-i,a=i*W,b=a+W,D=this.D,P={};for(const [n,m,o] of LAY){if(m==1)P[n]=D[a+o]*(1-k)+D[b+o]*k;else{const r=new Array(m);for(let j=0;j<m;j++)r[j]=D[a+o+j]*(1-k)+D[b+o+j]*k;P[n]=r}}return P}}
