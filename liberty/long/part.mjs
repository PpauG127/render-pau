// node part.mjs <largo> <a> <z> <salida> <fps> <q>
import {open} from './lib.mjs';import {spawn} from 'child_process';const [l,a0,z0,out,fps='24',q='.85']=process.argv.slice(2),a=+a0,z=+z0,FPS=+fps;process.env.PAGE='film.html';
let {b,p,s}=await open(`?q=${q}&l=${l}`);const N=Math.floor(await p.evaluate('N')/30*FPS),E=Math.min(z,N);
const f=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-framerate',''+FPS,'-i','-','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','medium','-tune','animation','-crf','21','-maxrate','7M','-bufsize','14M','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now();for(let i=a;i<E;i++){const d=await p.evaluate(t=>shot(t,.94),i/FPS+1e-4);if(!f.stdin.write(Buffer.from(d.slice(23),'base64')))await new Promise(r=>f.stdin.once('drain',r));if((i-a)%100===99)console.log(i,((Date.now()-t0)/1000/(i-a+1)).toFixed(3),'s/f')}
f.stdin.end();const c=await new Promise(r=>f.on('close',r));await b.close();s.close();if(c)process.exit(1);console.log('ok',E-a,'fotogramas')
