import re,os,collections,hashlib,json
R="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/data/sushi_v9_hard_negative_curated"
rx=re.compile(r'WIN_20260701_13_58_36_Pro_(\d+)')
res={}
for s in ['train','valid','test_internal']:
    fr=collections.defaultdict(list)
    for f in os.listdir(f"{R}/{s}/images"):
        m=rx.search(f)
        if m and 'private__' in f or (m and 'user_' not in f and 'public' not in f and f.startswith(('aug_','private'))):
            fr[int(m.group(1))].append(f)
    res[s]=fr
    ks=sorted(fr);print(s,'frames',len(ks),'files',sum(len(v) for v in fr.values()),'range',ks[0],ks[-1] if ks else None)
# interleaving
allf={s:set(v) for s,v in res.items()}
print('overlap train&valid',sorted(allf['train']&allf['valid'])[:20])
print('overlap train&test',sorted(allf['train']&allf['test_internal'])[:20])
print('overlap valid&test',sorted(allf['valid']&allf['test_internal'])[:20])
# blocks
lab=[(f,'train') for f in allf['train']]+[(f,'valid') for f in allf['valid']]+[(f,'test') for f in allf['test_internal']]
lab.sort()
blocks=[];cur=None
for f,s in lab:
    if cur and cur[0]==s: cur[2]=f;cur[3]+=1
    else:
        cur=[s,f,f,1];blocks.append(cur)
print(len(blocks),'blok');
for b in blocks: print(b)
# min cross-split gap
import itertools
tr=sorted(allf['train']);va=sorted(allf['valid']);te=sorted(allf['test_internal'])
def mingap(a,b): return min(abs(x-y) for x in a for y in b)
print('min gap train-valid',mingap(tr,va),'train-test',mingap(tr,te),'valid-test',mingap(va,te))
json.dump({k:sorted(v) for k,v in allf.items()},open('frames.json','w'))
