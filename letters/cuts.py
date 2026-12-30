import re,json,hashlib
src=open('story_src.txt').read().split('\n');S=json.load(open('story_src.json'));D=json.load(open('durs.json'));dur=iter([D[l['id']]['d'] for l in S['lines']])
out=[];scene='';cur=None;el=0;sp=None;other=None;cyc=0;carry=[];pose={};hid=set();shot='';total=0
# duracion restante de cada plano
durs=[D[l['id']]['d'] for l in S['lines']];li=0
def rest(i,k):
    t=0
    while i<len(src) and not src[i].startswith(('>','##')):
        m=re.match(r'^([A-Z]+)\|',src[i])
        if m:t+=durs[k]+.35;k+=1
        elif src[i].startswith('. '):t+=float(src[i][2:])
        i+=1
    return t
for i,l in enumerate(src):
    if l.startswith('##'):scene=l.split()[1];light=l.split()[2];hid=set();pose={};sp=other=None;cyc=0
    if l.startswith('>'):shot=l;el=0;carry=[]
    if l.startswith('* train'):carry.append(l)
    m=re.match(r'^[@~] (\w)(?::\w+)?\b(.*)',l)
    if m:
        c,r=m.groups()
        if ' hide' in r:hid.add(c)
        elif l[0]=='@':hid.discard(c)
        p=re.search(r'/(\w+)',r)
        if p:pose[c]=p.group(1)
    m=re.match(r'^([A-Z])\| (.*)',l)
    if m:
        w=m.group(1)
        if w!=sp and w!='N':
            if sp:other=sp
            sp=w
        r=rest(i,li);special=any(pose.get(c) in('hug','dance','danceF','read','write') for c in(w,other) if c) or scene=='road' or 'insert' in shot or 'memory' in light and scene=='pier' or scene=='street' and 'track' in shot
        if el>=5.2 and r>=2.4 and not special and w not in 'N' and other and other not in hid and w not in hid and w!=other:
            ex=' crowd=none' if 'crowd=none' in shot else '';a=' a=0' if ' a=0' in shot else ' a=180' if ' a=180' in shot else ' s=-1' if (' s=-1' in shot or scene=='garden' and light=='noon') else ''
            k=cyc%3;cyc+=1
            if k==1 and ('ots' in shot):k=2
            new=[f'> ots {other} {w} push=.95{ex}',f'> cow {w} a={56 if cyc%2 else -56} push=.95{ex}',f'> two {other} {w} h=1.3 push=.95{a}{ex}'][k]
            if pose.get(other) in('up','cheeks','point','show') or scene in('bedroom','pier') and k==1:new=f'> two {other} {w} h=1.3 push=.95{a}{ex}'
            elif scene=='wedding' and k==1:new=f'> ots {other} {w} push=.95{ex}'
            out.append(new+' auto=1');out+=carry;shot=new;el=0
        el+=durs[li]+.35;li+=1
    elif l.startswith('. '):el+=float(l[2:])
    out.append(l)
open('story.txt','w').write('\n'.join(out));print(sum('auto=1' in x for x in out),'cortes nuevos')
