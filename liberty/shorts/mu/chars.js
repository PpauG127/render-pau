// Personajes propios: dibujo plano con contorno negro. Unidades: 200 = altura; y hacia arriba.
const K='#17120f',LW=5;
const el=(g,x,y,a,b,r=0)=>{g.beginPath();g.ellipse(x,y,a,b,r,0,Math.PI*2)};
const fs=(g,f,w=LW)=>{if(f){g.fillStyle=f;g.fill()}if(w){g.strokeStyle=K;g.lineWidth=w;g.stroke()}};
const mix=(a,b,k)=>a+(b-a)*k;
export const CAST={
 you:{skin:'#fbf3e6',hat:'hard',body:'dunga',shoe:'#8a4a22',brow:'#5b3a1e',hair:'#7a4a24'},
 gary:{skin:'#ffd9bd',hat:'comb',body:'polo',shoe:'#fff',brow:'#c2702a',stache:'#c2702a',leg:'#f4efe2'},
 cop:{skin:'#b9794c',hat:'cop',body:'cop',shoe:'#1b1b26',brow:'#17120f',stache:'#2a1a12',fat:1.16},
 copa:{skin:'#f6d7b8',hat:'copa',body:'cop',shoe:'#1b1b26',brow:'#7a3b12',hair:'#a6501c'},
 mail:{skin:'#f6cfae',hat:'mail',body:'mail',shoe:'#3a2a1e',brow:'#e9e4da',stache:'#f1ede4',leg:'#6b7f9e'},
 tj:{skin:'#fbe3cc',hat:'wig',body:'coat',shoe:'#2a1c14',brow:'#8d8378',leg:'#f4efe2'},
};
function limb(g,ax,ay,hx,hy,bend,L,sleeve){const dx=hx-ax,dy=hy-ay,d=Math.hypot(dx,dy)||1,h=Math.sqrt(Math.max(0,L*L-(Math.min(d,2*L)/2)**2)),ex=(ax+hx)/2-dy/d*h*bend,ey=(ay+hy)/2+dx/d*h*bend;
 g.lineCap='round';g.lineJoin='round';g.strokeStyle=K;g.lineWidth=6.4;g.beginPath();g.moveTo(ax,ay);g.quadraticCurveTo(mix((ax+hx)/2,ex,1.7),mix((ay+hy)/2,ey,1.7),hx,hy);g.stroke();
 if(sleeve){const qx=mix(ax,ex,.62),qy=mix(ay,ey,.62);g.lineWidth=19;g.beginPath();g.moveTo(ax,ay);g.lineTo(qx,qy);g.stroke();g.strokeStyle=sleeve;g.lineWidth=11;g.beginPath();g.moveTo(ax,ay);g.lineTo(qx,qy);g.stroke()}return[ex,ey]}
const PROP={
 shovel(g){g.strokeStyle=K;g.lineCap='round';g.lineWidth=11;g.beginPath();g.moveTo(-30,34);g.lineTo(34,-30);g.stroke();g.strokeStyle='#c98d4e';g.lineWidth=5;g.stroke();g.strokeStyle=K;g.lineWidth=9;g.beginPath();g.moveTo(-38,28);g.lineTo(-24,42);g.stroke();g.save();g.translate(34,-30);g.rotate(-Math.PI*.25-Math.PI/2);g.beginPath();g.moveTo(-13,-2);g.lineTo(13,-2);g.lineTo(14,-24);g.quadraticCurveTo(8,-38,0,-42);g.quadraticCurveTo(-8,-38,-14,-24);g.closePath();fs(g,'#b9c6d0',4.4);g.fillStyle='#8a5a34';g.beginPath();g.moveTo(-11,-22);g.quadraticCurveTo(0,-14,11,-24);g.quadraticCurveTo(6,-36,0,-38);g.quadraticCurveTo(-7,-35,-11,-22);g.fill();g.restore()},
 flash(g){g.beginPath();g.roundRect(-14,-6,28,12,4);fs(g,'#2c3140',4);g.beginPath();g.moveTo(-14,-8);g.lineTo(-24,-12);g.lineTo(-24,12);g.lineTo(-14,8);g.closePath();fs(g,'#ffe88a',4)},
 clip(g){g.save();g.rotate(-.08);g.beginPath();g.roundRect(-18,-14,36,46,4);fs(g,'#b9793c',4);g.fillStyle='#fff';g.fillRect(-13,-9,26,34);g.strokeStyle='#9ab';g.lineWidth=2.4;for(let y=-3;y<20;y+=6){g.beginPath();g.moveTo(-8,y);g.lineTo(8,y);g.stroke()}g.beginPath();g.roundRect(-8,25,16,9,3);fs(g,'#c8d0d8',3);g.restore()},
 pillow(g){g.save();g.rotate(.1);g.scale(1.35,1.35);g.beginPath();g.moveTo(-34,-14);g.quadraticCurveTo(0,-20,34,-14);g.quadraticCurveTo(28,6,34,26);g.quadraticCurveTo(0,32,-34,26);g.quadraticCurveTo(-28,6,-34,-14);g.closePath();g.lineJoin='round';fs(g,'#ffffff',4.6);g.strokeStyle='#8ab4ea';g.lineWidth=3;for(const x of [-18,-6,6,18]){g.beginPath();g.moveTo(x,-13);g.lineTo(x,24);g.stroke()}g.restore()},
 fan(g){g.beginPath();g.moveTo(0,-4);g.arc(0,2,34,.35,Math.PI-.35);g.closePath();g.lineJoin='round';fs(g,'#ffd76a',4.4);g.strokeStyle='#e08a3a';g.lineWidth=2.6;for(const a of [.75,1.2,1.57,1.95,2.4]){g.beginPath();g.moveTo(0,2);g.lineTo(Math.cos(a)*32,2+Math.sin(a)*32);g.stroke()}},
 orange(g){el(g,0,16,19,18);fs(g,'#ff9a2a',4.4);g.beginPath();g.ellipse(7,35,9,4.5,.5,0,7);fs(g,'#5fae3a',3)},
 brick(g){g.beginPath();g.roundRect(-17,-3,34,16,3);fs(g,'#d15f42',4);g.fillStyle='#ffffff40';g.fillRect(-12,8,22,2.6)},
 trowel(g){g.strokeStyle=K;g.lineWidth=5;g.beginPath();g.moveTo(0,0);g.lineTo(10,2);g.lineTo(13,9);g.stroke();g.beginPath();g.moveTo(8,8);g.lineTo(20,9);g.lineTo(38,20);g.lineTo(12,20);g.closePath();fs(g,'#c8d3da',4);g.beginPath();g.roundRect(-9,-4,15,8,4);fs(g,'#e0a03a',4)},
 phone(g){g.save();g.rotate(-.2);g.beginPath();g.roundRect(-8,-10,16,32,4);fs(g,'#2c3a5a',4);g.fillStyle='#8fd4ff';g.fillRect(-4.5,-4,9,20);g.restore()},
 blow(g){g.beginPath();g.roundRect(-13,-15,26,34,5);fs(g,'#f2c230',4);g.fillStyle='#17301f';g.fillRect(-8.5,0,17,12);g.fillStyle='#7dff9a';g.font='900 9px Montserrat';g.save();g.scale(1,-1);g.textAlign='center';g.fillText('...',0,-4);g.restore();g.strokeStyle=K;g.lineWidth=8;g.beginPath();g.moveTo(-13,12);g.lineTo(-30,16);g.stroke();g.strokeStyle='#fff';g.lineWidth=3.6;g.stroke()},
 mug(g){g.beginPath();g.arc(13,6,7,-1.4,1.4);g.strokeStyle=K;g.lineWidth=4;g.stroke();g.beginPath();g.roundRect(-10,-4,22,22,4);fs(g,'#fff',4);g.fillStyle='#e8574a';g.fillRect(-7,3,16,5)},
 level(g){g.beginPath();g.roundRect(-46,-2,92,14,3);fs(g,'#f2b632',4);g.beginPath();g.roundRect(-12,1,24,8,4);fs(g,'#b8f27a',2.5);el(g,0,5,3.5,2.6);fs(g,'#fff',1.5)},
 plate(g){el(g,0,4,26,6);fs(g,'#fff',4)},
 burger(g){el(g,0,2,25,6);fs(g,'#fff',4);g.beginPath();g.roundRect(-15,4,30,6,3);fs(g,'#e0a052',3);g.beginPath();g.roundRect(-17,9,34,6,3);fs(g,'#6b3a1e',3);g.beginPath();g.roundRect(-17,14,34,4,2);fs(g,'#7cc540',2.5);g.beginPath();g.moveTo(-16,18);g.quadraticCurveTo(-14,33,0,33);g.quadraticCurveTo(14,33,16,18);g.closePath();fs(g,'#eaa24a',3.4);g.fillStyle='#fff3d0';for(const [x,y] of [[-7,25],[0,28],[7,24]]){el(g,x,y,1.7,1.1);g.fill()}},
 spatula(g){g.strokeStyle=K;g.lineWidth=5;g.beginPath();g.moveTo(0,-6);g.lineTo(0,34);g.stroke();g.beginPath();g.roundRect(-9,32,18,22,3);fs(g,'#cfd8de',4);g.strokeStyle=K;g.lineWidth=2.4;for(const x of [-3.5,3.5]){g.beginPath();g.moveTo(x,37);g.lineTo(x,48);g.stroke()}},
 plan(g){g.save();g.rotate(-.1);g.beginPath();g.rect(-30,-12,60,40);fs(g,'#f3e3bb',4);g.strokeStyle='#8a5a2c';g.lineWidth=2.6;for(const y of [0,15]){g.beginPath();for(let x=-24;x<=24;x+=2)g.lineTo(x,y+Math.sin(x*.26)*4.5);g.stroke()}g.restore()},
 book(g){g.beginPath();g.roundRect(-13,-6,26,32,3);fs(g,'#fff',4);g.strokeStyle='#8aa';g.lineWidth=2.4;for(let y=2;y<22;y+=5){g.beginPath();g.moveTo(-8,y);g.lineTo(8,y);g.stroke()}},
 stick(g){g.save();g.rotate(0);g.beginPath();g.roundRect(-3.5,-30,7,66,3);fs(g,'#c98d4e',3.4);g.restore()},
 donut(g){el(g,0,4,12,12);fs(g,'#ff9ec4',4);el(g,0,4,4.2,4.2);fs(g,'#fff6',3.4)},
};
function outfit(g,c,p){const w=22*(c.fat||1),b=26*(c.fat||1);const shape=()=>{g.beginPath();g.moveTo(-w,98);g.quadraticCurveTo(-w-2,104,-w+8,104);g.lineTo(w-8,104);g.quadraticCurveTo(w+2,104,w,98);g.lineTo(b,48);g.quadraticCurveTo(b,38,b-10,38);g.lineTo(-b+10,38);g.quadraticCurveTo(-b,38,-b,48);g.closePath()};
 if(c.body=='coat'){g.beginPath();g.moveTo(-w,92);g.lineTo(-w-10,24);g.lineTo(-6,30);g.lineTo(6,30);g.lineTo(w+10,24);g.lineTo(w,92);g.closePath();fs(g,'#7a3f22')}
 shape();g.save();g.clip();
 if(c.body=='dunga'){g.fillStyle='#ffffff';g.fillRect(-60,30,120,90);g.fillStyle='#e8453a';for(let y=60;y<104;y+=13)g.fillRect(-60,y,120,6);g.fillStyle='#3f78c9';g.fillRect(-60,30,120,34);g.fillRect(-15,60,30,26);g.fillStyle=K;g.fillRect(-15,84,30,2.6);g.lineWidth=2.6;g.strokeStyle=K;g.strokeRect(-15,64,30,21);g.strokeStyle='#3f78c9';g.lineWidth=7;for(const s of [-1,1]){g.beginPath();g.moveTo(s*12,84);g.lineTo(s*17,106);g.stroke();el(g,s*11,81,2.8,2.8);g.fillStyle='#ffd23c';g.fill()}g.strokeStyle='#2c579b';g.lineWidth=2.6;g.strokeRect(-9,64,18,12)}
 if(c.body=='polo'){g.fillStyle='#ff8fa8';g.fillRect(-60,30,120,90);g.fillStyle='#ffb3c4';for(let x=-54;x<60;x+=18)g.fillRect(x,30,6,90);g.fillStyle='#f4efe2';g.fillRect(-60,30,120,22);g.fillStyle='#8a5a2c';g.fillRect(-60,50,120,6);g.fillStyle='#ffd23c';g.fillRect(-5,49,10,8);g.fillStyle='#fff';g.beginPath();g.moveTo(-15,106);g.lineTo(0,86);g.lineTo(15,106);g.fill();g.strokeStyle=K;g.lineWidth=3;g.beginPath();g.moveTo(-15,106);g.lineTo(0,87);g.lineTo(15,106);g.stroke()}
 if(c.body=='cop'){g.fillStyle='#2f4c9c';g.fillRect(-60,30,120,90);g.fillStyle='#24397a';g.fillRect(-60,30,120,22);g.fillStyle=K;g.fillRect(-60,50,120,8);g.fillStyle='#e9c43a';g.fillRect(-6,50,12,8);g.fillStyle='#17223f';g.beginPath();g.moveTo(-5,106);g.lineTo(5,106);g.lineTo(4,72);g.lineTo(0,66);g.lineTo(-4,72);g.fill();g.fillStyle='#ffd23c';g.beginPath();for(let i=0;i<10;i++){const a=i*Math.PI/5+Math.PI/2,R=i&1?3.4:7.4;g.lineTo(14+Math.cos(a)*R,84+Math.sin(a)*R)}g.closePath();g.fill();g.strokeStyle=K;g.lineWidth=2;g.stroke()}
 if(c.body=='mail'){g.fillStyle='#8fb2de';g.fillRect(-60,30,120,90);g.fillStyle='#6b7f9e';g.fillRect(-60,30,120,22);g.fillStyle='#d8433a';g.fillRect(-60,50,120,5);g.fillStyle='#fff';g.beginPath();g.moveTo(-13,106);g.lineTo(0,88);g.lineTo(13,106);g.fill();g.fillStyle='#7a4a24';g.save();g.rotate(-.5);g.fillRect(-60,62,130,8);g.restore()}
 if(c.body=='coat'){g.fillStyle='#f0e2c0';g.fillRect(-60,30,120,90);g.fillStyle='#7a3f22';g.beginPath();g.moveTo(-60,110);g.lineTo(-10,110);g.lineTo(-14,30);g.lineTo(-60,30);g.fill();g.beginPath();g.moveTo(60,110);g.lineTo(10,110);g.lineTo(14,30);g.lineTo(60,30);g.fill();g.strokeStyle=K;g.lineWidth=3;for(const s of [-1,1]){g.beginPath();g.moveTo(s*10,110);g.lineTo(s*14,30);g.stroke()}g.fillStyle='#ffd23c';for(const y of [50,62,74]){el(g,0,y,2.4,2.4);g.fill()}g.fillStyle='#fff';el(g,0,98,11,9);g.fill();g.stroke();el(g,0,88,6,9);g.fill();g.stroke()}
 const q=g.createLinearGradient(-w,0,w+6,0);q.addColorStop(0,'#ffffff38');q.addColorStop(.35,'#ffffff00');q.addColorStop(.7,'#2a104000');q.addColorStop(1,'#2a104055');g.fillStyle=q;g.fillRect(-60,20,120,100);g.restore();shape();fs(g,null);
 if(p.scarf){g.beginPath();g.roundRect(-24,92,48,15,7);fs(g,p.scarf,4);g.beginPath();g.roundRect(8,64,13,34,4);fs(g,p.scarf,4)}}
function eye(g,x,y,m,gx,gy,skin,s=1){if(m=='happy'){g.lineWidth=5;g.strokeStyle=K;g.beginPath();g.arc(x,y-3,8,.35,Math.PI-.35);g.stroke();return}if(m=='shut'){g.lineWidth=5;g.strokeStyle=K;g.beginPath();g.arc(x,y+4,8,Math.PI+.35,-.35);g.stroke();return}if(m=='line'){g.lineWidth=5;g.strokeStyle=K;g.beginPath();g.moveTo(x-8,y);g.lineTo(x+8,y);g.stroke();return}
 const R=m=='wide'?12.5:10,Ry=m=='wide'?14:12;el(g,x,y,R*s,Ry*s);g.save();g.fillStyle='#fff';g.fill();g.clip();el(g,x+gx*4.5,y+gy*5,m=='wide'?3.8:5.6,m=='wide'?4.4:6.6);g.fillStyle=K;g.fill();el(g,x+gx*4.5-1.8,y+gy*5+2.4,1.8,1.9);g.fillStyle='#fff';g.fill();const lid=m=='half'?.52:m=='squint'?.38:0;if(lid){g.fillStyle=skin;g.fillRect(x-20,y+Ry-Ry*2*lid,40,40);g.fillStyle=K;g.fillRect(x-20,y+Ry-Ry*2*lid-2,40,4)}if(m=='squint'){g.fillStyle=skin;g.fillRect(x-20,y-Ry-20,40,20+Ry*.55);g.fillStyle=K;g.fillRect(x-20,y-Ry+Ry*.55-1,40,3)}g.restore();el(g,x,y,R*s,Ry*s);g.strokeStyle=K;g.lineWidth=3.6;g.stroke()}
function mouth(g,x,y,m,a,c){g.lineCap='round';g.strokeStyle=K;g.lineWidth=4.6;const op=(w,h)=>{el(g,x,y-2,w,h);g.save();g.fillStyle='#7c1f28';g.fill();g.clip();el(g,x,y-2-h*.75,w*.8,h*.6);g.fillStyle='#ff7f86';g.fill();if(w>8){g.fillStyle='#fff';g.fillRect(x-w,y-2+h*.62,w*2,h)}g.restore();el(g,x,y-2,w,h);g.stroke()};
 if(m=='talk'){op(8+a*4,1.8+a*10);return}if(m=='o'){op(6,7.5);return}if(m=='gasp'){op(9,13);return}
 if(m=='grin'){g.beginPath();g.moveTo(x-17,y+4);g.quadraticCurveTo(x,y-24,x+17,y+4);g.closePath();g.save();g.fillStyle='#7c1f28';g.fill();g.clip();g.fillStyle='#fff';g.fillRect(x-20,y-1,40,8);el(g,x,y-14,9,6);g.fillStyle='#ff7f86';g.fill();g.restore();g.lineJoin='round';g.stroke();return}
 if(m=='laugh'){const h=17+a*5;g.beginPath();g.moveTo(x-21,y+6);g.quadraticCurveTo(x,y-h*2.1,x+21,y+6);g.closePath();g.save();g.fillStyle='#7c1f28';g.fill();g.clip();g.fillStyle='#fff';g.fillRect(x-24,y+1,48,9);el(g,x,y-h*.85,11,8);g.fillStyle='#ff7f86';g.fill();g.restore();g.lineJoin='round';g.stroke();return}
 if(m=='puff'){el(g,x-2,y-1,4,4.4);g.fillStyle='#7c1f28';g.fill();g.stroke();return}
 g.beginPath();if(m=='smile'){g.moveTo(x-12,y+2);g.quadraticCurveTo(x,y-9,x+12,y+2)}else if(m=='smirk'){g.moveTo(x-9,y-3);g.quadraticCurveTo(x+4,y-8,x+14,y+4)}else if(m=='frown'){g.moveTo(x-11,y-6);g.quadraticCurveTo(x,y+5,x+11,y-6)}else if(m=='wobble'){g.moveTo(x-13,y-3);g.quadraticCurveTo(x-8,y+4,x-3,y-2);g.quadraticCurveTo(x+2,y-8,x+6,y-2);g.quadraticCurveTo(x+9,y+3,x+13,y-3)}else{g.moveTo(x-9,y-1);g.lineTo(x+9,y-1)}g.stroke()}
export function drawChar(g,id,p,t){const c=CAST[id],sk=c.skin;p={face:0,tilt:0,lean:0,sq:0,eyes:'open',gx:0,gy:0,brow:0,browA:0,mouth:'smile',talk:0,L:[-34,52],R:[34,52],walk:null,sit:0,...p};
 const bob=p.walk!=null?Math.abs(Math.sin(p.walk*Math.PI))*5:Math.sin(t*2.6+id.length)*1.1,dy=p.sit?-30:0;
 g.save();
 // piernas
 const leg=(s,ph)=>{let fx=s*13,fy=0,kx=0;if(p.sit){fx=s*17+(p.face||.4)*34;fy=4;}else if(p.walk!=null){fx+=Math.sin(ph)*17;fy=Math.max(0,Math.cos(ph))*9}const hx=s*11,hy=44+dy+bob*.5;g.lineCap='round';g.strokeStyle=K;if(c.leg){g.lineWidth=15;g.beginPath();g.moveTo(hx,hy);g.lineTo(fx,fy+6);g.stroke();g.strokeStyle=c.leg;g.lineWidth=7.5;g.beginPath();g.moveTo(hx,hy);g.lineTo(fx,fy+6);g.stroke()}else{g.lineWidth=6.4;g.beginPath();g.moveTo(hx,hy);g.quadraticCurveTo((hx+fx)/2+(p.sit?0:Math.sin(ph)*5*(p.walk!=null)),(hy+fy)/2+(p.sit?14:0),fx,fy+5);g.stroke()}el(g,fx+(p.face>=0?4:-4)*(p.sit?0:1),fy+4,11,6);fs(g,c.shoe,4)};
 const ph=(p.walk||0)*Math.PI*2;leg(-1,ph);leg(1,ph+Math.PI);
 g.translate(0,dy+bob);g.translate(0,40);g.rotate(p.lean);g.scale(1+p.sq*.5,1-p.sq);g.translate(0,-40);
 const sl={dunga:'#ffffff',polo:'#ff8fa8',cop:'#2f4c9c',mail:'#8fb2de',coat:'#7a3f22'}[c.body],sw=20*(c.fat||1);
 const arm=(s,h,prop,rot,bend)=>{limb(g,s*sw,93,h[0],h[1],bend??(s*(h[1]>93?-1:1)),33,sl);if(prop){g.save();g.translate(h[0],h[1]);g.rotate(rot||0);if(s<0&&p.flip)g.scale(-1,1);PROP[prop](g);g.restore()}el(g,h[0],h[1],8.2,8.2);fs(g,sk,4.2)};
 if(p.Lback)arm(-1,p.L,p.pL,p.rL,p.bL);if(p.Rback)arm(1,p.R,p.pR,p.rR,p.bR);
 outfit(g,c,p);
 if(!p.Lback&&p.L[1]<100)arm(-1,p.L,p.pL,p.rL,p.bL);if(!p.Rback&&p.R[1]<100)arm(1,p.R,p.pR,p.rR,p.bR);
 // cabeza
 g.save();g.translate(0,104);g.rotate(p.tilt);g.translate(0,46);const rx=55*(1+(p.puff||0)*.08),ry=51,fx=p.face*17;
 if(c.hat=='wig'){for(const s of [-1,1]){el(g,s*50,-12,14,18);fs(g,'#f2efe9',4.4);el(g,s*49,12,13,15);fs(g,'#f2efe9',4.4)}el(g,-p.face*30,24,42,36);fs(g,'#f2efe9')}
 if(c.hat=='copa'){el(g,-p.face*20-Math.sign(p.face||1)*38,4,17,17);fs(g,c.hair)}
 for(const s of c.hat=='wig'||c.hat=='copa'?[]:[-1,1]){const X=s*(rx-1)-p.face*9;el(g,X,-6,8,11);fs(g,sk,4.4)}
 el(g,0,0,rx,ry);g.fillStyle=sk;g.fill();g.save();g.clip();
 let q=g.createRadialGradient(-16,20,10,0,0,64);q.addColorStop(0,'#ffffff66');q.addColorStop(.55,'#ffffff00');q.addColorStop(.86,'#7a4a8a26');q.addColorStop(1,'#5a3a8a4d');g.fillStyle=q;g.fillRect(-70,-70,140,140);
 g.fillStyle='#ff6f6f55';for(const s of [-1,1]){el(g,fx+s*31,-15,10,7);g.fill()}
 if(c.hair&&c.hat!='copa'){g.fillStyle=c.hair;for(const s of [-1,1]){g.beginPath();g.ellipse(s*54-p.face*8,8,11,17,0,0,7);g.fill()}}
 if(c.hat=='copa'){g.fillStyle=c.hair;g.beginPath();g.moveTo(-60,60);g.lineTo(-60,6);g.quadraticCurveTo(fx-36,8,fx-14,34);g.quadraticCurveTo(fx+20,20,60,2);g.lineTo(60,60);g.fill();g.strokeStyle=K;g.lineWidth=3.6;g.stroke()}
 if(c.hat=='wig'){g.fillStyle='#f2efe9';g.beginPath();g.moveTo(-60,60);g.lineTo(-60,10);g.quadraticCurveTo(fx-30,20,fx-8,32);g.quadraticCurveTo(fx+20,34,60,10);g.lineTo(60,60);g.fill();g.strokeStyle=K;g.lineWidth=3.6;g.stroke()}
 g.restore();el(g,0,0,rx,ry);fs(g,null,5.4);
 // cara
 let e=p.eyes;const bl=(t*.37+id.charCodeAt(0)*.13)%1;if(bl<.035&&(e=='open'||e=='half'))e='line';
 const ey=2;eye(g,fx-17,ey,e,p.gx,p.gy,sk);eye(g,fx+17,ey,e,p.gx,p.gy,sk);
 g.strokeStyle=c.brow;g.lineCap='round';for(const s of [-1,1]){const by=ey+19+p.brow*6+(p.brow1&&s>0?7:0),a=p.browA*s*5;g.strokeStyle=K;g.lineWidth=9.5;g.beginPath();g.moveTo(fx+s*17-10,by-(s<0?-a*s:a)*1);g.quadraticCurveTo(fx+s*17,by+4,fx+s*17+10,by+(s<0?-a*s:a));g.stroke();g.strokeStyle=c.brow;g.lineWidth=5.5;g.stroke()}
 if(p.tear){g.fillStyle='#6cc4ff';g.strokeStyle=K;g.lineWidth=3;for(const s of [-1,1]){g.beginPath();const X=fx+s*(34+((t*40)%14)),Y=-4-((t*40)%14);g.moveTo(X,Y+9);g.quadraticCurveTo(X+7,Y-3,X,Y-6);g.quadraticCurveTo(X-7,Y-3,X,Y+9);g.fill();g.stroke()}}
 if(id=='tj'){g.strokeStyle=K;g.lineWidth=4;g.beginPath();g.moveTo(fx+1,-2);g.quadraticCurveTo(fx+10,-13,fx+1,-14);g.stroke()}
 if(p.puff){for(const s of [-1,1]){el(g,fx+s*30,-20,15*p.puff,13*p.puff);g.fillStyle='#ff9d8f';g.fill();g.strokeStyle=K;g.lineWidth=3;g.stroke()}}
 mouth(g,fx+(p.puff?0:2),-25,p.mouth,p.talk,c);
 if(c.stache){g.beginPath();const X=fx+1,Y=-13;g.moveTo(X,Y+4);g.quadraticCurveTo(X-12,Y+8,X-22,Y-5);g.quadraticCurveTo(X-10,Y-6,X,Y-3);g.quadraticCurveTo(X+10,Y-6,X+22,Y-5);g.quadraticCurveTo(X+12,Y+8,X,Y+4);g.closePath();g.lineJoin='round';fs(g,c.stache,3.6)}
 // gorro
 const hx=p.face*6;g.lineJoin='round';const HT=p.hat||c.hat;
 if(HT=='night'){g.beginPath();g.moveTo(-54,24);g.bezierCurveTo(-50,70,-6,92,26,84);g.quadraticCurveTo(66,76,78,34+Math.sin(t*3)*4);g.quadraticCurveTo(62,50,54,24);g.closePath();fs(g,'#7a8cf0',5.4);g.save();g.clip();g.strokeStyle='#c4ccff';g.lineWidth=8;for(const x of [-34,-4,26,56]){g.beginPath();g.moveTo(x-8,10);g.lineTo(x+10,100);g.stroke()}g.restore();g.beginPath();g.roundRect(-60,15,120,15,7);fs(g,'#fff',4.6);el(g,79,30+Math.sin(t*3)*4,10,10);fs(g,'#fff',4.4)}
 if(HT=='mail'){g.beginPath();g.moveTo(-52,24);g.bezierCurveTo(-56,76,56,76,52,24);g.closePath();fs(g,'#4a6ea8',5.4);g.beginPath();g.moveTo(-40+hx*3,24);g.quadraticCurveTo(hx*3,6,40+hx*3,24);g.closePath();fs(g,'#2c4470',5);g.beginPath();g.roundRect(-14+hx*2,38,28,18,3);fs(g,'#fff',3.6);g.strokeStyle='#d8433a';g.lineWidth=3;g.beginPath();g.moveTo(-14+hx*2,55);g.lineTo(hx*2,45);g.lineTo(14+hx*2,55);g.stroke()}
 if(HT=='hard'){g.beginPath();g.moveTo(-54+hx*.3,24);g.bezierCurveTo(-56,84,56,84,54+hx*.3,24);g.closePath();fs(g,'#ffc928',5.4);g.save();g.clip();g.fillStyle='#ffe27a';el(g,-22,56,16,12,.5);g.fill();g.fillStyle='#e79a14';g.fillRect(-60,18,120,10);g.restore();g.beginPath();g.roundRect(-9+hx,26,18,44,8);fs(g,'#ffd84f',4.4);g.beginPath();g.roundRect(-62+hx*2.4,17,124,12,6);fs(g,'#ffc928',5)}
 if(HT=='cop'||HT=='copa'){g.beginPath();g.moveTo(-52,26);g.bezierCurveTo(-78,62,-40,72,0,70);g.bezierCurveTo(40,72,78,62,52,26);g.closePath();fs(g,'#2f4c9c',5.4);g.beginPath();g.moveTo(-54,20);g.lineTo(54,20);g.lineTo(53,36);g.lineTo(-53,36);g.closePath();fs(g,'#1c2748',5);g.beginPath();g.moveTo(-40+hx*3,22);g.quadraticCurveTo(hx*3,0,40+hx*3,22);g.closePath();fs(g,'#12131c',5);el(g,hx*2.4,46,9,10);fs(g,'#ffd23c',4)}
 if(HT=='comb'){g.strokeStyle=K;g.lineCap='round';for(let i=0;i<5;i++){g.beginPath();g.moveTo(-46+i*4,24+i*6);g.bezierCurveTo(-26,60+i*3,20,62+i*1.4,48-i*3,28+i*4);g.lineWidth=7.4;g.strokeStyle=K;g.stroke();g.lineWidth=3.4;g.strokeStyle='#e08a3a';g.stroke()}}
 if(p.muffs){g.strokeStyle=K;g.lineWidth=7;g.beginPath();g.arc(0,2,59,.1,Math.PI-.1);g.stroke();for(const s of [-1,1]){el(g,s*57,-4,13,17);fs(g,'#ff5a5a',4.6)}}
 if(p.sweat){const y=30-((t*22)%26);g.beginPath();g.moveTo(52,y+14);g.quadraticCurveTo(63,y-2,53,y-7);g.quadraticCurveTo(43,y-2,52,y+14);fs(g,'#7fd0ff',3.6)}
 g.restore();
 if(!p.Lback&&p.L[1]>=100)arm(-1,p.L,p.pL,p.rL,p.bL);if(!p.Rback&&p.R[1]>=100)arm(1,p.R,p.pR,p.rR,p.bR);
 g.restore()}
// Perro salchicha (de lado, cuerpo ondulado como el muro)
export function drawDog(g,p,t){p={walk:null,wave:1,face:1,mouth:0,...p};g.save();g.scale(p.face,1);const w=t*7,ph=p.walk!=null?p.walk*Math.PI*2:0,bx=x=>Math.sin((x+80)/160*Math.PI*2.4+(p.walk!=null?ph*.5:0))*9*p.wave;g.lineCap='round';g.lineJoin='round';
 const legs=[-68,-54,50,66];legs.forEach((x,i)=>{const s=p.walk!=null?Math.sin(ph+i*1.7)*9:0;g.strokeStyle=K;g.lineWidth=15;g.beginPath();g.moveTo(x,34+bx(x));g.lineTo(x+s,8);g.stroke();g.strokeStyle=i%2?'#a85f2c':'#8f4d22';g.lineWidth=7;g.stroke()});
 g.strokeStyle=K;g.lineWidth=11;g.beginPath();g.moveTo(-82,52+bx(-82));g.quadraticCurveTo(-104,66,-104+Math.sin(w)*10,92);g.stroke();g.strokeStyle='#b96a32';g.lineWidth=5;g.stroke();
 const path=()=>{g.beginPath();for(let x=-78;x<=74;x+=6)g.lineTo(x,44+bx(x))};path();g.strokeStyle=K;g.lineWidth=46;g.stroke();path();g.strokeStyle='#b96a32';g.lineWidth=36;g.stroke();g.save();g.translate(0,-9);path();g.strokeStyle='#e0a064';g.lineWidth=13;g.stroke();g.restore();
 g.save();g.translate(92,80+bx(74));g.rotate((p.tilt||0));el(g,0,0,31,28);fs(g,'#b96a32');g.beginPath();g.moveTo(16,8);g.quadraticCurveTo(64,8,62,-8);g.quadraticCurveTo(58,-22,14,-18);fs(g,'#c87a40');el(g,60,-1,7.5,6.5);fs(g,K,2);if(p.mouth){g.beginPath();g.ellipse(38,-19,7,11,.2,0,7);fs(g,'#ff7f86',3.6)}if(p.sleep){g.strokeStyle=K;g.lineWidth=4;g.beginPath();g.arc(12,10,6,Math.PI+.3,-.3);g.stroke()}else{el(g,12,9,6.5,8);fs(g,'#fff',3.4);el(g,14,8,3.2,4.4);g.fillStyle=K;g.fill()}g.beginPath();g.ellipse(-14,-6+Math.sin(w*.5)*1.5,13,27,.25,0,7);fs(g,'#7d411c');g.restore();
 if(p.blanket){g.beginPath();g.moveTo(-70,70+bx(-70));for(let x=-70;x<=46;x+=6)g.lineTo(x,70+bx(x)+Math.sin(x*.12)*1.5);g.lineTo(52,16);for(let x=52;x>=-76;x-=16)g.quadraticCurveTo(x-4,8,x-16,14);g.closePath();fs(g,'#ff7d6b',5);g.save();g.clip();g.strokeStyle='#ffd23c';g.lineWidth=7;for(const x of [-50,-22,6,34]){g.beginPath();g.moveTo(x,90);g.lineTo(x,0);g.stroke()}g.restore()}
 g.beginPath();g.save();g.translate(66,54+bx(66));g.rotate(-.7);g.beginPath();g.roundRect(-5,-19,10,38,4);fs(g,'#3aa6d8',3.6);g.restore();g.restore()}
