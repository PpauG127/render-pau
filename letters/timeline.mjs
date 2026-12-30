import fs from 'fs';import {execSync} from 'child_process';
const S=JSON.parse(fs.readFileSync('story.json')),D=JSON.parse(fs.readFileSync('durs.json'));const LN=Object.fromEntries(S.lines.map(l=>[l.id,l]));let t=0,prev=null;const shots=[],lines=[],sfx=[],scenes=[];let sc=-1;
const love=new Set(['love','dream','tender','sad']);
for(const h of S.shots){if(h.sc!=sc){sc=h.sc;t=Math.round((t+(sc?.25:0))*24)/24;scenes.push(t);prev=null;if(shots.length)shots.at(-1).e=t}const s=t,mu=S.scenes[sc].music,g=love.has(mu)?1.35:1;const ev=[];let q=t+(h.first?.45:.12);for(const it of h.items){if(it.k=='l'){const l=LN[it.id];q+=(prev==null?.05:prev==l.w?.26:.34)*g;const d=D[it.id].d;lines.push({w:l.w,s:+q.toFixed(3),e:+(q+d).toFixed(3),f:D[it.id].f,t:l.t});it.s=q;q+=d;prev=l.w}else if(it.k=='p')q+=it.d;else if(it.k=='ev')ev.push({t:+(q+.02).toFixed(3),o:it.o});else if(it.k=='sfx')sfx.push({n:it.n,t:+(q+it.d).toFixed(3)});else if(it.k=='fx')it.s=+q.toFixed(3)}
  q+=.17*g;q=Math.max(q,s+.7);t=Math.round(q*24)/24;shots.push({s,e:t,ev});}
fs.writeFileSync('story.json',JSON.stringify(S));
const N=Math.ceil(t*24)+4,env={};execSync('true');fs.writeFileSync('timing0.json',JSON.stringify({end:t,scenes,shots,lines,sfx}));console.log('end',t,(t/60).toFixed(2)+' min',shots.length,'shots avg',(t/shots.length).toFixed(2),'max',Math.max(...shots.map(x=>x.e-x.s)).toFixed(1));
