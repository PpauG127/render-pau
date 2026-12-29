import json,numpy as np,soundfile as sf
T=json.load(open('timing0.json'));F=30;N=int(T['end']*F)+6;env={}
for l in T['lines']:
    w=l['w']
    if w=='N':continue
    e=env.setdefault(w,[0]*N);a,sr=sf.read(f"voice/{l['f']}.wav");h=sr/F;v=[float(np.sqrt(np.mean(a[int(i*h):int(i*h+h)]**2)+1e-9)) for i in range(int(len(a)/h)+1) if int(i*h)<len(a)];m=np.percentile(v,92)
    for i,x in enumerate(v):e[int(round(l['s']*F))+i]=round(min(1,max(0,(x/m-.08)*1.05))**.8,2)
T['env']=env;json.dump(T,open('timing.json','w'))
