// node render.mjs i,j,k...   one mp4 per shot in seg/
import {open} from './browser.mjs';import {spawn} from 'child_process';import fs from 'fs';
const L=process.argv[2].split(',').map(Number);fs.mkdirSync('seg',{recursive:true});let {b,p}=await open(1.125);const S=await p.evaluate(()=>INFO);const F=i=>Math.round(S[i].s*30),END=Math.round(S.at(-1).e*30);let done=0;
for(const i of L){const f=`seg/${String(i).padStart(3,'0')}.mp4`;if(fs.existsSync(f))continue;const a=F(i),z=i+1<S.length?F(i+1):END,t0=Date.now(),tmp=`seg/tmp${i}.mp4`;
  if(done>1100){await b.close();({b,p}=await open(1.125));done=0}
  const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','20','-preset','medium','-profile:v','high','-g','60','-video_track_timescale','15360',tmp],{stdio:['pipe','inherit','inherit']});
  for(let k=a;k<z;k++){await p.evaluate(t=>draw(t),k/30+1e-4);const j=await p.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(j))await new Promise(r=>ff.stdin.once('drain',r));done++}
  ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));if(c===0)fs.renameSync(tmp,f);console.log(i,z-a,'frames',((Date.now()-t0)/1000/(z-a)).toFixed(2),'s/frame',c)}
await b.close();
