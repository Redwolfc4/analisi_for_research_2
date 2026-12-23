"""Before/after label pairs (v9 against v11) for the relabelling report."""
import csv,glob,os
import cv2,numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B='data/sushi_v9_hard_negative_curated';A='data/sushi_v11_gunkan_unified';R=list(csv.DictReader(open(A+'/change_log.csv')))
def find(root,split,img):
    for s in (split,split.replace('test_internal','test')):
        p=f'{root}/{s}/images/{img}'
        if os.path.exists(p):return p
def lab(p):
    q=os.path.splitext(p.replace('/images/','/labels/'))[0]+'.txt';return [l.split() for l in open(q)] if os.path.exists(q) else []
N={0:'surf clam',1:'capelin roe gunkan',2:'crab meat',3:'plain inari',4:'tako',5:'salmon',6:'ebi shrimp',7:'tamago classic',8:'tilapia',9:'maguro',10:'aburi salmon',11:'aburi salmon mayo',12:'corn mayo gunkan',13:'gunkan_nori',14:'kani',15:'kani salad inari',16:'kappa maki',17:'tamago kani uramaki',18:'tamago maki',19:'tamago nigiri',20:'tobiko gunkan'}
def pick(f):
    for r in R:
        if f(r) and find(B,r['split'],r['image']) and r['image'] not in used:used.add(r['image']);return r
used=set();ex=[('Merge (corn mayo)',lambda r:r['change']=='merge' and r['old_class']=='12'),('Merge (tobiko)',lambda r:r['change']=='merge' and r['old_class']=='20'),('Missing box added',lambda r:r['change']=='add_box' and r['split']=='train'),('Torched salmon class',lambda r:r['change']=='class_change' and r['old_class']=='10'),('Tilapia label was gunkan',lambda r:r['change']=='class_change' and r['old_class']=='8')]
fig,ax=plt.subplots(2,5,figsize=(15,6.6))
for j,(t,f) in enumerate(ex):
    r=pick(f);print(t,r['split'],r['image'],r['old_class'],r['new_class'])
    for i,(root,n) in enumerate(((B,'before (v9)'),(A,'after (v11)'))):
        p=find(root,r['split'],r['image']);im=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB);h,w=im.shape[:2];a=ax[i,j];a.imshow(im);a.axis('off');a.set_title(f'{t}\n{n}',fontsize=10)
        X,Y,W,H=(float(r[k]) for k in 'xywh')
        for l in lab(p):
            c=int(l[0]);x,y,bw,bh=map(float,l[1:5]);hit=abs(x-X)<.02 and abs(y-Y)<.02
            a.add_patch(plt.Rectangle(((x-bw/2)*w,(y-bh/2)*h),bw*w,bh*h,fill=False,ec='#D55E00' if hit else '#0072B2',lw=2.6 if hit else 1.2))
            if hit:a.text(.02,.03,N[c],transform=a.transAxes,color='w',fontsize=9,bbox=dict(fc='#D55E00',ec='none',pad=2))
        if i==0 and r['change']=='add_box':a.text(.02,.03,'no box',transform=a.transAxes,color='w',fontsize=9,bbox=dict(fc='#D55E00',ec='none',pad=2))
plt.tight_layout(h_pad=3);plt.savefig('reports/gunkan_nori_audit_20261223/figures/before_after_labels.png',dpi=130)
