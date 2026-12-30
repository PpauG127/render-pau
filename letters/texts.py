import json,re
t=json.load(open('timing.json'));L=t['lines'];sc=t['scenes']
names=dict(N='NARRATOR',V='VIOLET',J='JACK',T='TEDDY',C='CORDELIA',M='AUGUSTA',G='GRANDMA WINNIE',R='ROSIE',P='MINISTER',K='CONDUCTOR',S='SAM')
desc=dict(N='a warm friend telling you the story; only three lines in the whole film',V='Violet Harrington, 24: bright, romantic, gets braver as the story goes',J='Jack Callahan, printer, mid 20s: low, shy, kind',T='Teddy Langley, fiance, mid 20s: charming, vain, a little lost',C='Cordelia, mid 20s: silky, sharp, coral lipstick',M='Augusta Harrington, Violet\'s mother, 50s: elegant, cold, cracks at the wedding',G='Grandma Winnie, 70s: dry, fearless, soft underneath',R='Rosie, the maid and best friend: fast and blunt',P='the minister: patient, tired',K='train conductor: loud, calling out',S='Sam, 70s: gentle, only at the end')
for x in L:
    x['t']=x['t'].strip()
tc=lambda s:'%02d:%02d:%02d,%03d'%(s//3600,s//60%60,s%60,round(s*1000)%1000)
def wrap(s):
    if len(s)<=42:return s
    w=s.split();best=min(range(1,len(w)),key=lambda i:abs(len(' '.join(w[:i]))-len(' '.join(w[i:]))));return ' '.join(w[:best])+'\n'+' '.join(w[best:])
cues=[]
for x in L:
    s=x['t'];parts=[s]
    while max(map(len,parts))>84:
        out=[]
        for p in parts:
            if len(p)<=84:out.append(p);continue
            c=[m.end() for m in re.finditer(r'[.!?…,;:]+["”]?\s',p)] or [m.end() for m in re.finditer(r'\s',p)]
            k=min(c,key=lambda i:abs(i-len(p)/2)-(6 if p[i-2] in '.!?' else 0));k=k if 12<k<len(p)-12 else min((m.end() for m in re.finditer(r'\s',p)),key=lambda i:abs(i-len(p)/2));out+=[p[:k].strip(),p[k:].strip()]
        parts=out
    a=x['s'];d=x['e']-x['s'];n=sum(map(len,parts))
    for p in parts:
        b=a+d*len(p)/n;cues.append([a,b,p]);a=b
cues.sort()
for i,c in enumerate(cues):
    nx=cues[i+1][0] if i+1<len(cues) else t['end'];c[1]=max(c[0]+.3,min(max(c[1]+.15,c[0]+1),nx-.03))
open('out/subtitles.srt','w').write('\n'.join(f'{i+1}\n{tc(a)} --> {tc(b)}\n{wrap(s)}\n' for i,(a,b,s) in enumerate(cues)))
heads=[(q['set'],q['light']) for q in json.load(open('story.json'))['scenes']]
o=['THE LETTERS - VOICE SCRIPT','Total length %d:%02d. Each line shows when it starts and how long it can last (seconds).'%(t['end']//60,t['end']%60),'Keep each line close to its length so the mouths match, or send the new audio and the picture gets re-timed.','','CHARACTERS']
for k in names:
    n=sum(x['w']==k for x in L)
    if n:o.append(f'  {names[k]} ({n} lines): {desc[k]}')
si=0
for i,x in enumerate(L):
    while si<len(sc) and x['s']>=sc[si]-1e-3:
        o+=['',f'--- SCENE {si+1}: {heads[si][0]}, {heads[si][1]} ({int(sc[si]//60)}:{int(sc[si]%60):02d}) ---'];si+=1
    o.append(f"[{int(x['s']//60):02d}:{x['s']%60:04.1f} | {x['e']-x['s']:.1f}s] {names[x['w']]}: {x['t']}")
open('out/voice_script.txt','w').write('\n'.join(o)+'\n')
print(len(cues),max(len(c[2]) for c in cues),min(c[1]-c[0] for c in cues),max(len(c[2])/(c[1]-c[0]) for c in cues),{x['w'] for x in L},len(heads))
