import json
S=json.load(open('timing.json'))['shots'];P=90;only=json.load(open('render.json')).get('only')
F=[round(s['s']*24) for s in S]+[round(S[-1]['e']*24)];I=only or list(range(len(S)));P=min(P,len(I))
tot=sum(F[i+1]-F[i] for i in I);parts=[[] for _ in range(P)];a=0
for i in I:
    parts[min(P-1,int(a*P/tot))].append(i);a+=F[i+1]-F[i]
print('matrix='+json.dumps({'include':[{'part':k,'shots':' '.join(map(str,p))} for k,p in enumerate(parts) if p]}))
