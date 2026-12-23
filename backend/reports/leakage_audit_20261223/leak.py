import json,collections,numpy as np
R=json.load(open('hashes.json'))
S=['train','valid','test_internal']
by={s:[r for r in R if r['split']==s] for s in set(r['split'] for r in R)}
print({s:len(v) for s,v in by.items()})
# exact
sha=collections.defaultdict(set)
for r in R: sha[r['sha']].add(r['split'])
cross=[h for h,v in sha.items() if len(v)>1]
print('exact sha cross-split groups:',len(cross))
for h in cross[:5]: print(h[:12],[ (r['split'],r['file'][:40]) for r in R if r['sha']==h][:4])
# within split exact dup
for s in S:
    c=collections.Counter(r['sha'] for r in by[s]); print(s,'within-split exact dup groups',sum(1 for v in c.values() if v>1))
pc=lambda x:bin(x).count('1')
def pairs(a,b,key,thr):
    out=[]
    for x in a:
        for y in b:
            d=pc(x[key]^y[key])
            if d<=thr: out.append((d,x,y))
    return out
for A,B in [('train','valid'),('train','test_internal'),('valid','test_internal')]:
    for fam in ['private','public']:
        a=[r for r in by[A] if r['family']==fam and not r['aug']];b=[r for r in by[B] if r['family']==fam]
        ds=np.array([[pc(x['ph']^y['ph']) for y in b] for x in a])
        mn=ds.min(axis=1)
        print(f"{A}->{B} {fam}: n={len(a)}x{len(b)} nearest-pHash distance dist: min={mn.min()} <=4:{(mn<=4).sum()} <=8:{(mn<=8).sum()} <=10:{(mn<=10).sum()} median={np.median(mn):.0f}")
