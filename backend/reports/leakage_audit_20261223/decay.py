import json,collections,numpy as np,os
R=json.load(open('hashes.json'))
pc=lambda x:bin(x).count('1')
# one representative (non-aug) per private frame, per split
rep={}
for r in R:
    if r['family']=='private' and r['split'] in('train','valid','test_internal') and not r['aug'] and r['frame'] not in rep: rep[r['frame']]=r
fr=sorted(rep);print('private source frames:',len(fr))
# similarity decay by frame distance (all pairs, same block irrelevant)
bins=collections.defaultdict(list)
for i,a in enumerate(fr):
    for b in fr[i+1:]:
        d=b-a
        if d<=60: bins[min((d-1)//5,11)].append(pc(rep[a]['ph']^rep[b]['ph']))
print('frame-distance bin -> median pHash dist, % pairs <=10 (n)')
for k in sorted(bins): v=np.array(bins[k]);print(f"  {k*5+1}-{k*5+5}: median {np.median(v):.0f}, <=10: {100*(v<=10).mean():.0f}% (n={len(v)})")
# frame spacing
d=np.diff(fr);print('consecutive source-frame spacing: median',np.median(d),'min',d.min(),'max',d.max(), 'share of spacing==1:',(d==1).mean().round(2))
# class distribution
RD="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/data/sushi_v9_hard_negative_curated"
names={i:n for i,n in enumerate(['hokkigai','capelin','crab','inari','tako','salmon','ebi','tamago_cl','tilapia','maguro','aburi','aburi_mayo','corn','gunkan_nori','kani_nigiri','kani_salad','kappa','uramaki','tamago_maki','tamago_nigiri','tobiko'])}
cnt={s:collections.Counter() for s in['train','valid','test_internal']};img={s:collections.defaultdict(set) for s in cnt}
bad=collections.Counter()
for s in cnt:
    for f in os.listdir(f"{RD}/{s}/labels"):
        for ln in open(f"{RD}/{s}/labels/{f}"):
            p=ln.split()
            if len(p)!=5: bad['fmt']+=1;continue
            c=int(p[0]);x,y,w,h=map(float,p[1:])
            if not(0<=c<21): bad['cls']+=1
            if w<=0 or h<=0: bad['zero']+=1
            if x-w/2<-1e-3 or y-h/2<-1e-3 or x+w/2>1+1e-3 or y+h/2>1+1e-3: bad['oob']+=1
            cnt[s][c]+=1;img[s][c].add(f)
print('annotation problems',dict(bad))
print('cls name           train(box/img) valid test_internal')
for c in range(21): print(f"{c:2d} {names[c]:14s}",*[f"{cnt[s][c]:5d}/{len(img[s][c]):4d}" for s in cnt])
print('TOTAL boxes',{s:sum(v.values()) for s,v in cnt.items()})
