import os,re,hashlib,json,sys,collections
import numpy as np
from PIL import Image
from scipy.fft import dctn
B="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/data"
V10=B+"/sushi_v10_gap30_split";V9=B+"/sushi_v9_hard_negative_curated"
rx=re.compile(r'WIN_20260701_13_58_36_Pro_(\d+)')
def ph(p):
    im=np.asarray(Image.open(p).convert('L').resize((32,32),Image.BILINEAR),dtype=np.float32)
    d=dctn(im,norm='ortho')[:8,:8];m=np.median(d.flatten()[1:]);return int(''.join('1' if x else '0' for x in (d>m).flatten()),2)
def fam(f):
    if rx.search(f):return 'private'
    if 'public__' in f:return 'public'
    return 'syn_or_other'
def load(root,splits):
    rows=[]
    for s in splits:
        d=f"{root}/{s}/images"
        if not os.path.isdir(d):continue
        for f in sorted(os.listdir(d)):
            p=f"{d}/{f}";m=rx.search(f)
            rows.append(dict(split=s,file=f,fam=fam(f),frame=int(m.group(1)) if m else None,sha=hashlib.sha256(open(p,'rb').read()).hexdigest(),ph=ph(p),
              lab=os.path.exists(f"{root}/{s}/labels/{os.path.splitext(f)[0]}.txt")))
    return rows
S=['train','valid','test_internal','test_hard_negative_fresh','test_hard_negative_historical','hard_negative_dev']
r10=load(V10,S);r9=load(V9,S)
json.dump(r10,open('r10.json','w'))
out={}
# 7 counts
c=lambda r:collections.Counter(x['split'] for x in r)
out['counts_v9']=c(r9);out['counts_v10']=c(r10)
out['priv_frames_v10']={s:len({x['frame'] for x in r10 if x['split']==s and x['fam']=='private'}) for s in S}
out['priv_frames_v9']={s:len({x['frame'] for x in r9 if x['split']==s and x['fam']=='private'}) for s in S}
out['missing_labels_v10']=sum(1 for x in r10 if not x['lab'])
# 1,2,3 frames
fr={s:sorted({x['frame'] for x in r10 if x['split']==s and x['fam']=='private'}) for s in ['train','valid','test_internal']}
out['frame_overlap']={f"{a}-{b}":sorted(set(fr[a])&set(fr[b])) for a,b in [('train','valid'),('train','test_internal'),('valid','test_internal')]}
def mg(a,b):return min(abs(x-y) for x in a for y in b)
out['min_gap']={f"{a}-{b}":mg(fr[a],fr[b]) for a,b in [('train','valid'),('train','test_internal'),('valid','test_internal')]}
out['train_ranges']=None
def ranges(l):
    o=[];s=p=l[0]
    for x in l[1:]:
        if x!=p+1:o.append((s,p));s=x
        p=x
    o.append((s,p));return o
out['ranges']={k:ranges(v) for k,v in fr.items()}
# valid/test identical to v9
d9={(x['split'],x['file']):x['sha'] for x in r9}
for s in ['valid','test_internal']:
    a={x['file']:x['sha'] for x in r10 if x['split']==s};b={x['file']:x['sha'] for x in r9 if x['split']==s}
    out[f'{s}_identical_v9']=(a==b)
# 4 exact dups cross-split (all splits incl negatives) and within
bysha=collections.defaultdict(set)
for x in r10:bysha[x['sha']].add(x['split'])
out['sha_cross_split']=sum(1 for v in bysha.values() if len(v)>1)
shaset=collections.defaultdict(list)
for x in r10:shaset[x['sha']].append(x['file'])
out['sha_within_dup_groups']=sum(1 for v in shaset.values() if len(v)>1)
# 5 near dup: pHash eval(valid,test,neg) vs train, by family
def ham(a,b):return bin(a^b).count('1')
tr=[x for x in r10 if x['split']=='train']
res={}
for s in ['valid','test_internal','test_hard_negative_fresh','test_hard_negative_historical','hard_negative_dev']:
    for f in ['private','public','syn_or_other']:
        q=[x for x in r10 if x['split']==s and x['fam']==f]
        if not q:continue
        t=[y for y in tr if y['fam']==f] if f!='syn_or_other' else tr
        ds=[min(ham(x['ph'],y['ph']) for y in t) for x in q]
        res[f"{s}|{f}"]=dict(n=len(q),min=min(ds),med=float(np.median(ds)),le8=sum(d<=8 for d in ds),le10=sum(d<=10 for d in ds))
out['phash_vs_train']=res
# 6 public-private overlap: sha + phash between public and private across all splits
pub=[x for x in r10 if x['fam']=='public'];prv=[x for x in r10 if x['fam']=='private']
out['public_private_sha_overlap']=len({x['sha'] for x in pub}&{x['sha'] for x in prv})
out['public_private_phash_min']=min(ham(a['ph'],b['ph']) for a in pub for b in prv)
# synthetic vs eval
syn=[x for x in r10 if x['split']=='train' and x['fam']=='syn_or_other']
ev=[x for x in r10 if x['split'] in('valid','test_internal') and x['fam']=='syn_or_other']
out['syn_in_valid_test']=len(ev)
# public source-stem overlap
pst=lambda f:re.sub(r'\.rf\.[0-9a-f]+\.jpg$','',re.sub(r'^(aug_[a-z_]+?_)?','',f))
stems=collections.defaultdict(set)
for x in pub:
    f=x['file'];f=re.sub(r'^aug_(hflip|bright_up|bright_down)_','',f);f=re.sub(r'\.rf\.[0-9a-f]+\.jpg$','',f);stems[f].add(x['split'])
out['public_stem_cross_split']=sum(1 for v in stems.values() if len(v)>1)
# 8 class dist (boxes)
def dist(root,s):
    c=collections.Counter()
    d=f"{root}/{s}/labels"
    for f in os.listdir(d):
        for l in open(f"{d}/{f}"):
            p=l.split()
            if p:c[int(p[0])]+=1
    return c
out['classdist']={s:{k:dist(V10,s)[k] for k in range(21)} for s in ['train','valid','test_internal']}
out['classdist_v9_train']={k:dist(V9,'train')[k] for k in range(21)}
print(json.dumps(out,indent=1,default=str))
