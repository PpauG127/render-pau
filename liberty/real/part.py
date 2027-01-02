# python3 part.py a b salida.mp4 [ancho] [muestras]
import json,sys,os,base,time,subprocess,shutil,importlib
asc=importlib.import_module(os.environ.get('MOD') or json.load(open('job.json')).get('mod','asc'))
from base import *
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; W=int(sys.argv[4]) if len(sys.argv)>4 else 1080; S=int(sys.argv[5]) if len(sys.argv)>5 else 12
d=f'/tmp/fr_{a}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); f=a
while f<b:
    ta,tb,fn=next(x for x in asc.ESC if x[0]-1e-6<=f/FPS<x[1]-1e-6); g=f
    while g<b and g/FPS<tb-1e-6: g+=1
    base.sc=sc=init(W,S); asc.base.sc=sc; fn(f-1,g,ta,tb)
    for k in range(f,g): t0=time.time(); sc.frame_set(k); sc.render.filepath=f'{d}/{k:05d}.jpg'; bpy.ops.render.render(write_still=True); print('##',k,fn.__name__,round(time.time()-t0,1),flush=True)
    f=g
n=len(os.listdir(d)); assert n==b-a,(n,b-a)
subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-start_number',str(a),'-i',d+'/%05d.jpg','-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','14','-preset','medium','-g','30',out],check=True)
