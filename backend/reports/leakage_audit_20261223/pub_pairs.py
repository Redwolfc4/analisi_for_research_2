import json
from PIL import Image,ImageDraw
R="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/data/sushi_v10_gap30_split"
r=json.load(open('r10.json'));ham=lambda a,b:bin(a^b).count('1')
P={s:[x for x in r if x['split']==s and x['fam']=='public'] for s in('train','valid','test_internal')}
out=[]
for a,b in(('train','valid'),('train','test_internal'),('valid','test_internal')):
    for x in P[a]:
        for y in P[b]:
            d=ham(x['ph'],y['ph'])
            if d<=8:out.append((d,a,x['file'],b,y['file']))
out.sort();print(len(out))
W=520;im=Image.new('RGB',(2*W+10,len(out)*(W+30)),'white');dr=ImageDraw.Draw(im)
for i,(d,a,f,b,g) in enumerate(out):
    print(d,a,f,'|',b,g)
    for k,(s,n) in enumerate(((a,f),(b,g))):
        t=Image.open(f"{R}/{s}/images/{n}").convert('RGB');t.thumbnail((W,W));im.paste(t,(k*(W+10),i*(W+30)+25));dr.text((k*(W+10)+4,i*(W+30)+6),f"d={d} {s}: {n[:60]}",fill='black')
im.save('pub_pairs.png');print(im.size)
