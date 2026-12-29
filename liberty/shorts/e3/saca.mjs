// node saca.mjs <short> <salida> t1 t2 ... | f:a:b   (escena para Blender)
import {open} from './lib.mjs';import fs from 'fs';
const [s,out,...ts]=process.argv.slice(2);const {b,p,s:sv}=await open(`?s=${s}&q=.05`);await p.waitForFunction('window.XP');if(process.env.SINCAP)await p.evaluate(()=>{window.SINCAP=1});const f=fs.openSync(out,'w');let T;
if(ts[0].startsWith('f:')){const [,a,z]=ts[0].split(':').map(Number);T=[];for(let i=a;i<z;i++)T.push([i,i/(+process.env.FPS||30)])}else T=ts.map(t=>[Math.round(t*30),+t]);
const od=out+'_ov';fs.rmSync(od,{recursive:true,force:true});fs.mkdirSync(od);
for(const [i,t] of T){const r=await p.evaluate(t=>XP.frame(t),t);fs.writeSync(f,r.slice(0,-1)+`,"i":${i}}\n`);if(await p.evaluate(t=>OVN(t),t)){const d=await p.evaluate(t=>OVER(t),t);fs.writeFileSync(`${od}/${String(i).padStart(5,'0')}.png`,Buffer.from(d.split(',')[1],'base64'))}}
fs.closeSync(f);await b.close();sv.close();console.log('saca',T.length,(fs.statSync(out).size/1e6).toFixed(1)+'MB');
