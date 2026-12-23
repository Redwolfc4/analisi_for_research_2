import csv,os,re,hashlib,collections
from PIL import Image,ImageDraw
D='data/sushi_v11_gunkan_unified'
r=[x for x in csv.DictReader(open(D+'/change_log.csv')) if x['change']=='add_box'];im={}
for x in r:im.setdefault((x['split'],x['image']),[]).append(x)
pick=[k for k in im if 'private__' in k[1] or True];Z=190;aug=[('train',f) for f in sorted(os.listdir(D+'/train/images')) if f.startswith('aug_hflip_private') and re.search('Pro_(0050|0109|0482|0151)_',f)]
it=list(im)+aug;s=Image.new('RGB',(9*(Z+2),((len(it)+8)//9)*(Z+13)),'white');d=ImageDraw.Draw(s)
for i,(sp,f) in enumerate(it):
    m=Image.open(f'{D}/{sp}/images/{f}').convert('RGB').resize((Z,Z));q=ImageDraw.Draw(m)
    for l in open(f'{D}/{sp}/labels/'+f.rsplit('.',1)[0]+'.txt'):
        c,x,y,w,h=map(float,l.split())
        if c==13:q.rectangle([(x-w/2)*Z,(y-h/2)*Z,(x+w/2)*Z,(y+h/2)*Z],outline='lime',width=2)
    a,b=i%9*(Z+2),i//9*(Z+13);s.paste(m,(a,b+12));g=re.search(r'Pro_(\d+)|IMG_(\d+)',f);d.text((a,b),f"{i} {sp[:2]} {g[0]} {f[-9:-4]}",fill='black')
s.save('reports/gunkan_nori_audit_20261223/visual/v11_added_boxes.png');print(len(it))
# validation
cnt={};H=collections.defaultdict(set)
for sp in('train','valid','test_internal'):
    I=sorted(os.listdir(f'{D}/{sp}/images'));L=set(os.listdir(f'{D}/{sp}/labels'));assert {i.rsplit('.',1)[0]+'.txt' for i in I}==L
    c=collections.Counter();empty=0
    for i in I:
        H[hashlib.sha256(open(f'{D}/{sp}/images/{i}','rb').read()).hexdigest()].add(sp)
        rows=[l.split() for l in open(f'{D}/{sp}/labels/'+i.rsplit('.',1)[0]+'.txt') if l.strip()];empty+=not rows
        assert len({tuple(x) for x in rows})==len(rows),i
        for x in rows:
            k=int(x[0]);v=list(map(float,x[1:]));assert k not in(1,12,20) and 0<=k<21 and all(0<=t<=1 for t in v) and v[2]*v[3]>1e-5,(i,x);c[k]+=1
    fr={int(m[1]) for i in I if (m:=re.search(r'Pro_(\d+)_',i))};cnt[sp]=fr;print(sp,len(I),'empty',empty,'boxes',sum(c.values()),dict(sorted(c.items())))
print('cross-split identical',sum(len(v)>1 for v in H.values()));P=list(cnt)
for a,b in((0,1),(0,2),(1,2)):print(P[a],P[b],min(abs(i-j) for i in cnt[P[a]] for j in cnt[P[b]]))
