// story.txt -> story.json (scenes, shots, items). See README for the shorthand.
import fs from 'fs';
const L=fs.readFileSync('story.txt','utf8').split('\n');const scenes=[],shots=[],lines=[];let sc=null,sh=null,ln=0;
const num=s=>/^-?[\d.]+(,-?[\d.]+)+$/.test(s);
const tok=(a)=>{const o={};for(const k of a){if(num(k)){const v=k.split(',').map(Number);o.x=v[0];o.z=v[1];if(v.length>2)o.ry=v[2]}else if(k[0]=='/'){const [p,q]=k.slice(1).split(':');o.pose=p;o.prop=q??null}else if(k[0]=='^')o.look=k.slice(1);else if(k[0]=='>'){const [p,m]=k.slice(1).split(':');o.to=p.split(',').map(Number);o.gait=m??'walk'}else if(k=='sit'||k=='stand')o.sit=k=='sit'?1:0;else if(k=='hide')o.hide=1;else if(k=='show')o.hide=0;else if(/^\w+=/.test(k)){const i=k.indexOf('=');const v=k.slice(i+1);o[k.slice(0,i)]=isNaN(+v)?v:+v}else o.mood=k}return o};
L.forEach((raw,i)=>{const s=raw.trim();if(!s||s.startsWith('//'))return;const E=m=>{throw new Error(`line ${i+1}: ${m}: ${s}`)};
  if(s.startsWith('##')){const a=s.slice(2).trim().split(/\s+/);sc={set:a[0],light:a[1],music:a[2],opt:tok(a.slice(3)),id:scenes.length};scenes.push(sc);sh=null;sc.pre=[];return}
  if(s[0]=='>'){const a=s.slice(1).trim().split(/\s+/);const o={},args=[];for(const k of a.slice(1)){if(/^\w+=/.test(k)){const j=k.indexOf('='),v=k.slice(j+1);o[k.slice(0,j)]=isNaN(+v)?v:+v}else args.push(k)}sh={sc:sc.id,cam:a[0],args,o,at:[],items:[],ln:i+1};if(sc.pre){sh.at.push(...sc.pre);sh.first=1;sc.pre=null}shots.push(sh);return}
  if(s[0]=='@'){const a=s.slice(1).trim().split(/\s+/);const [c,k]=a[0].split(':');const o={c,...tok(a.slice(1))};if(k)o.cos=k;(sh?sh.at:sc.pre).push(o);return}
  if(!sh)E('no shot');
  if(s[0]=='~'){const a=s.slice(1).trim().split(/\s+/);const [c,k]=a[0].split(':');const o={c,...tok(a.slice(1))};if(k)o.cos=k;sh.items.push({k:'ev',o});return}
  if(s[0]=='.'){sh.items.push({k:'p',d:+s.slice(1)||.5});return}
  if(s[0]=='!'){const a=s.slice(1).trim().split(/\s+/);sh.items.push({k:'sfx',n:a[0],d:+(a[1]??0)});return}
  if(s[0]=='*'){const a=s.slice(1).trim();const j=a.indexOf(' ');sh.items.push({k:'fx',n:j<0?a:a.slice(0,j),a:j<0?'':a.slice(j+1)});return}
  const m=s.match(/^([A-Z]+)\|\s*(.+)$/);if(!m)E('?');const id='l'+String(++ln).padStart(3,'0');lines.push({id,w:m[1],t:m[2],sh:shots.length-1});sh.items.push({k:'l',id,w:m[1]})});
fs.writeFileSync('story.json',JSON.stringify({scenes,shots,lines}));const w=lines.reduce((a,l)=>a+l.t.split(/\s+/).length,0);const cnt={};shots.forEach(s=>cnt[s.cam]=(cnt[s.cam]??0)+1);console.log(scenes.length,'scenes',shots.length,'shots',lines.length,'lines',w,'words',JSON.stringify(cnt));
