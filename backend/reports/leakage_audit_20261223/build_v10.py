import json,re,os,csv,collections,shutil,sys
GAP=30
B="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend"
SRC=f"{B}/data/sushi_v9_hard_negative_curated";DST=f"{B}/data/sushi_v10_gap30_split"
OUT=f"{B}/reports/leakage_audit_20261223"
R=json.load(open('hashes.json'))
def idx(f):
    m=re.search(r'WIN_20260701_13_58_36_Pro_(\d+)',f)
    if m: return ('private',int(m.group(1)))
    m=re.search(r'public__IMG_(\d+)',f)
    if m: return ('public',int(m.group(1)))
    return (None,None)
ev=collections.defaultdict(set)
for r in R:
    if r['split'] in('valid','test_internal'):
        fam,i=idx(r['file'])
        if fam: ev[fam].add(i)
rows=[]
for r in R:
    fam,i=idx(r['file']);status='keep';why='';dmin=''
    if r['split']=='train' and fam=='private':
        dmin=min(abs(i-e) for e in ev[fam])
        if dmin<GAP: status='excluded_gap';why=f'train {fam} index {i} is {dmin} from nearest valid/test index'
    rows.append(dict(split=r['split'],file=r['file'],family=fam or 'other',index=i if i is not None else 'NA',min_dist_to_eval=dmin,status=status,reason=why,sha256=r['sha']))
ex=[r for r in rows if r['status']!='keep']
print('excluded train images',len(ex),collections.Counter((r['family']) for r in ex))
print('train kept',sum(1 for r in rows if r['split']=='train' and r['status']=='keep'))
# class counts removed
RD=SRC;rem=collections.Counter();tot=collections.Counter()
for r in rows:
    if r['split']!='train': continue
    lf=f"{SRC}/train/labels/{os.path.splitext(r['file'])[0]}.txt"
    for ln in open(lf):
        c=int(ln.split()[0]);tot[c]+=1
        if r['status']!='keep': rem[c]+=1
print({c:(rem[c],tot[c]) for c in sorted(tot)})
if '--build' not in sys.argv: sys.exit()
assert not os.path.exists(DST)
def link(a,b):
    try: os.link(a,b)
    except OSError: shutil.copy2(a,b)
for r in rows:
    if r['status']!='keep': continue
    s=r['split']
    for sub,ext in(('images',''),('labels','.txt')):
        fn=r['file'] if sub=='images' else os.path.splitext(r['file'])[0]+ext
        os.makedirs(f"{DST}/{s}/{sub}",exist_ok=True);link(f"{SRC}/{s}/{sub}/{fn}",f"{DST}/{s}/{sub}/{fn}")
y=open(f"{SRC}/data.yaml").read().replace('backend/data/sushi_v9_hard_negative_curated','backend/data/sushi_v10_gap30_split')
open(f"{DST}/data.yaml",'w').write(y)
open(f"{OUT}/revised_data.yaml",'w').write(y)
for nm,key in(('train','train'),('val','valid'),('test','test_internal')):
    with open(f"{OUT}/revised_{nm}_manifest.csv",'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for r in rows:
            if r['split']==key and r['status']=='keep': w.writerow(r)
with open(f"{OUT}/excluded_gap_manifest.csv",'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();[w.writerow(r) for r in ex]
print('built')
