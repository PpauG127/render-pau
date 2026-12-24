// node part.mjs <short> <fotograma inicial> <final> <salida.mp4>
import {open} from './lib.mjs';import {spawn} from 'child_process';const [a,z]=process.argv.slice(3,5).map(Number),V=process.argv[2],out=process.argv[5],FPS=30;process.env.PAGE='film.html';
let {b,p,s}=await open('?q=1&v='+V);const N=await p.evaluate('N'),E=Math.min(z,N);
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',''+FPS,'-i','-','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-tune','animation','-crf','20','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now();for(let i=a;i<E;i++){const d=await p.evaluate(t=>shot(t,.94),i/FPS);if(!f.stdin.write(Buffer.from(d.slice(23),'base64')))await new Promise(r=>f.stdin.once('drain',r));if((i-a)%200===199)console.log(i,((Date.now()-t0)/1000/(i-a+1)).toFixed(3),'s/f')}
f.stdin.end();const c=await new Promise(r=>f.on('close',r));await b.close();s.close();if(c)process.exit(1);console.log('ok',E-a,'fotogramas')
