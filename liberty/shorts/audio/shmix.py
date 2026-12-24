import json,sys,subprocess,audiolib as A
M=json.load(open('moods.json'))
for v in sys.argv[1:]:
    T=json.load(open(f'shorts/{v}.timing.json')); S=json.load(open(f'snd/{v}_sfx.json')); L=T['lines']; a,b=M[v]
    last=[l for l in L if l.get('who')][-1]; pre=[l for l in L if l['t']<last['t']][-1]; n=len(L); mid=L[max(1,n//2)]['t']; end=T['dur']
    mo=[(0,mid,a),(mid,pre['t']+.0 if pre['d']>1.2 else L[-3]['t'],b)] ; mo.append((last['end']-.05,end+.15,b))
    d=A.mix(T,S,f'snd/{v}_vo.wav',mo,f'snd/{v}',vol=.17)
    for x in ('','_bed'):
        f=f'snd/{v}{x}'; r=subprocess.run(['ffmpeg','-hide_banner','-i',f+'.wav','-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
        if x=='' : g=j
        af=f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={g['input_i']}:measured_TP={g['input_tp']}:measured_LRA={g['input_lra']}:measured_thresh={g['input_thresh']}:offset={g['target_offset']}:linear=true" if x=='' else f"volume={-14-float(g['input_i']):.2f}dB,alimiter=limit=.89"
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-af',af,'-ar','48000','-c:a','aac','-b:a','224k',f+'.m4a'],check=True)
    print(v,round(d,1),g['input_i'],flush=True)
