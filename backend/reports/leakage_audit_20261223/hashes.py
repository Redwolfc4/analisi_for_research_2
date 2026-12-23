import os,re,hashlib,json,numpy as np
from PIL import Image
from scipy.fft import dctn
R="/run/media/salahudin/New Volume/github/analisi_for_research_2/backend/data/sushi_v9_hard_negative_curated"
rx=re.compile(r'WIN_20260701_13_58_36_Pro_(\d+)')
def phash(p):
    im=np.asarray(Image.open(p).convert('L').resize((32,32),Image.BILINEAR),dtype=np.float32)
    d=dctn(im,norm='ortho')[:8,:8]; m=np.median(d.flatten()[1:]); return int(''.join('1' if x else '0' for x in (d>m).flatten()),2)
def dhash(p):
    im=np.asarray(Image.open(p).convert('L').resize((9,8),Image.BILINEAR),dtype=np.int16)
    return int(''.join('1' if x else '0' for x in (im[:,1:]>im[:,:-1]).flatten()),2)
rows=[]
for s in ['train','valid','test_internal','test_hard_negative_fresh','test_hard_negative_historical','hard_negative_dev']:
    d=f"{R}/{s}/images"
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        p=f"{d}/{f}"; m=rx.search(f)
        fam='private' if m else ('public' if 'public__' in f else ('syn' if f.startswith(('syn_','aug_hflip_syn','user_','tight','aug_hflip_user')) else 'other'))
        rows.append(dict(split=s,file=f,family=fam,frame=int(m.group(1)) if m else None,aug=f.startswith('aug_'),
          sha=hashlib.sha256(open(p,'rb').read()).hexdigest(),ph=phash(p),dh=dhash(p)))
json.dump(rows,open('hashes.json','w'));print(len(rows))
