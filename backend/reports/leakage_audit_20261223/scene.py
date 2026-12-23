# Same-scene search among public images across splits: ORB + homography inliers (geometric check, unlike pHash)
import cv2,os,csv,itertools,sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor
R="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/data/sushi_v10_gap30_split"
cv2.setNumThreads(1)
def feat(a):
    s,f=a;im=cv2.imread(f"{R}/{s}/images/{f}",0);im=cv2.resize(im,(480,480));k,d=cv2.ORB_create(800).detectAndCompute(im,None)
    return s,f,np.float32([p.pt for p in k]),d
F=None
def init(x):
    global F;F=x
def row(i):
    s,f,p,d=F[i];bf=cv2.BFMatcher(cv2.NORM_HAMMING);best=[]
    for j,(s2,f2,p2,d2) in enumerate(F):
        if s2 not in ('train','valid') or s2==s or (s=='valid' and s2!='train'):continue
        m=[a for a,b in (x for x in bf.knnMatch(d,d2,k=2) if len(x)==2) if a.distance<.75*b.distance]
        if len(m)<12:n=0
        else:
            H,mk=cv2.findHomography(p[[a.queryIdx for a in m]],p2[[a.trainIdx for a in m]],cv2.RANSAC,5);n=0 if mk is None else int(mk.sum())
        best.append((n,s2,f2))
    best.sort(reverse=True);return [(s,f,*b) for b in best[:3]]
if __name__=="__main__":
    items=[(s,f) for s in('train','valid','test_internal') for f in sorted(os.listdir(f"{R}/{s}/images")) if f.startswith('public__')]
    import re
    seen=set();items=[x for x in items if (k:=(x[0],re.search(r'IMG_\d+',x[1])[0] if re.search(r'IMG_\d+',x[1]) else x[1])) not in seen and not seen.add(k)]
    with ProcessPoolExecutor(6) as e:fs=list(e.map(feat,items,chunksize=20))
    q=[i for i,x in enumerate(fs) if x[0]!='train'];print({s:sum(x[0]==s for x in fs) for s in('train','valid','test_internal')},flush=True)
    with ProcessPoolExecutor(6,initializer=init,initargs=(fs,)) as e:rows=[r for rr in e.map(row,q,chunksize=4) for r in rr]
    csv.writer(open('scene.csv','w')).writerows([('split','file','inliers','other_split','other_file')]+rows)
    for t in(15,20,30,40,60):
        print(t,{s:len({r[1] for r in rows if r[0]==s and r[2]>=t}) for s in('valid','test_internal')})
