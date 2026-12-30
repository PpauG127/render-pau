import {open} from './browser.mjs';import fs from 'fs';const {b,p}=await open(.1);const N=await p.evaluate(()=>INFO.length);const [m,k]=process.argv.slice(2).map(Number);
for(let i=0;i<N;i++){if(i%m!=k)continue;const r=await p.evaluate(i=>{window._nr=1;const S=INFO[i],a=Math.round(S.s*24),z=Math.round(S.e*24),out=[];let pv=null,pc=null,pd=null;
 // camera dependence on previous state
 for(let f=a;f<z;f+=(f-a<6||z-f<8)?1:3){draw(f/24+1e-4);const q=window._snap;if(pv){const gone=pv.filter(x=>!q.v.includes(x)),neu=q.v.filter(x=>!pv.includes(x));if(gone.length||neu.length)out.push([f-a,'-'+gone,'+'+neu])}pv=q.v}
 window._oldcam=1;let old=0;const g=(t,x)=>{draw(S.s+.01);window._setcam(x);draw(t);return window._snap.c};const t=S.s+(S.e-S.s)*.5;const A=g(t,[9,2,9]),B=g(t,[-9,2,-9]);old=Math.hypot(...A.map((v,j)=>v-B[j]));window._oldcam=0;const C=g(t,[9,2,9]),E=g(t,[-9,2,-9]);const neu=Math.hypot(...C.map((v,j)=>v-E[j]));const ch=Math.min(Math.hypot(...A.map((v,j)=>v-C[j])),Math.hypot(...B.map((v,j)=>v-C[j])));
 return{i,cam:S.cam,set:S.set,n:z-a,out,old:+old.toFixed(3),neu:+neu.toFixed(3)}},i);if(r.out.length||r.old>.001||r.neu>.001)console.log(JSON.stringify(r))}
console.log('fin');await b.close();
