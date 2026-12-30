import {open} from './browser.mjs';const {b,p}=await open(.1);const N=await p.evaluate(()=>INFO.length);const dif=(a,b)=>Math.hypot(...a.map((v,j)=>v-b[j]));const ch=[];
for(let i=0;i<N;i++){const [A,B,S]=await p.evaluate(i=>[_path(i,1),_path(i,0),INFO[i]],i);const m=Math.max(...A.map((a,k)=>dif(a,B[k])));if(m>1e-6)ch.push(i),console.log('cambia',i,S.cam,m.toFixed(3));
 const j=P=>{const d=P.slice(1).map((v,k)=>dif(v,P[k]));const r=[];for(let k=9;k<d.length-7;k++){const pr=Math.max(d[k-1],d[k+1]);if(d[k]>.012&&d[k]>3*pr)r.push([k+1,+d[k].toFixed(3)])}return r};const ja=j(A),jb=j(B);if(ja.length||jb.length)console.log('salto',i,S.cam,'antes',JSON.stringify(ja),'ahora',JSON.stringify(jb))}
console.log(JSON.stringify(ch));await b.close();
