import json,sys,subprocess,audiolib as A
l=sys.argv[1]; T=json.load(open(f'longs/{l}.timing.json')); S=json.load(open(f'snd/{l}_sfx.json')); M=[(x['t'],x['mood']) for x in T['lines'] if x.get('mood')]; 
if not M or M[0][0]>1: M=[(0,'curious')]+M
M[0]=(0,M[0][1]); mo=[(a,(M[i+1][0] if i+1<len(M) else T['dur']),m) for i,(a,m) in enumerate(M)]
d=A.mix(T,S,f'snd/{l}_vo.wav',mo,f'snd/{l}',vol=.16)
f=f'snd/{l}'; r=subprocess.run(['ffmpeg','-hide_banner','-i',f+'.wav','-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; g=json.loads(r[r.rindex('{'):r.rindex('}')+1])
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={g['input_i']}:measured_TP={g['input_tp']}:measured_LRA={g['input_lra']}:measured_thresh={g['input_thresh']}:offset={g['target_offset']}:linear=true",'-ar','48000','-c:a','aac','-b:a','224k',f+'.m4a'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'_bed.wav','-af',f"volume={-14-float(g['input_i']):.2f}dB,alimiter=limit=.89",'-ar','48000','-c:a','aac','-b:a','224k',f+'_bed.m4a'],check=True)
print(l,round(d/60,2),'min',g['input_i'],'moods',len(M))
