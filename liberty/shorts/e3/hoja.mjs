// node hoja.mjs <short> <q> <ancho> <cols> t1 t2 … | n:24
import {open} from './lib.mjs';import fs from 'fs';import {execSync} from 'child_process';
const [s,q,wd,co,...ts]=process.argv.slice(2);const {b,p,s:sv}=await open(`?s=${s}&q=${q}`);const D=await p.evaluate('DUR');let T=ts;if(ts[0]?.startsWith('n:')){const n=+ts[0].slice(2);T=Array.from({length:n},(_,i)=>(.05+i*(D-.15)/(n-1)).toFixed(2))}
execSync('rm -rf st && mkdir st');let i=0;for(const t of T){try{const d=await p.evaluate(([t,w])=>small(t,w),[+t,+wd]);fs.writeFileSync(`st/${String(i).padStart(3,'0')}_${t}.jpg`,Buffer.from(d.split(',')[1],'base64'))}catch(e){console.log('ERR',t,e.message.slice(0,300))}i++}
execSync(`montage -label '%t' st/*.jpg -tile ${co}x -geometry +3+3 -pointsize 14 sheet.jpg`);await b.close();sv.close();console.log('ok',D,T.length)
