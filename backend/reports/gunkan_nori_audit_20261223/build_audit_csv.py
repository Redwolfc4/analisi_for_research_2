"""Read-only audit of gunkan_nori (class 13) in sushi_v9. Writes per_image_audit.csv; changes no dataset file.
Frame lists come from visual inspection of the un-augmented private frames (see visual/)."""
import os,re,csv,json,collections
D='data/sushi_v9_hard_negative_curated';H=os.path.dirname(os.path.abspath(__file__))
WRONG={38,39,40};MISSING={29,34,37,43,48,50,109,117};PARTIAL={48,117};BLUR={0,3,5,31,49,115}
rows=[];cnt=collections.Counter()
for sp in('train','valid','test_internal'):
    for f in sorted(os.listdir(f'{D}/{sp}/images')):
        b=os.path.splitext(f)[0];L=[l.split() for l in open(f'{D}/{sp}/labels/{b}.txt') if l.strip()];n=sum(l[0]=='13' for l in L)
        m=re.search(r'Pro_(\d+)_jpg\.rf',b);fr=int(m[1]) if m else None
        src='private' if 'private__' in b else 'syn_hn' if 'syn_hn' in b else 'syn_gn' if 'syn_gn' in b else 'public' if 'public' in b else 'other'
        aug='private__' in b and not b.startswith('private__')
        cats=[]
        if src=='private' and fr in WRONG and n:cats.append(('F','one gunkan_nori box sits on a salmon nigiri with mayonnaise','change class of that box after manual check'))
        if src=='private' and fr in MISSING:cats.append(('G','creamy gunkan visible but has no box'+(' (cut by the frame edge)' if fr in PARTIAL else ''),'draw a new box by hand'))
        if src=='private' and fr in BLUR and n:cats.append(('I','strong motion blur','manual review'))
        if src=='syn_hn':cats.append(('G*','synthetic topped gunkan with an empty label; positive under the new definition','decision needed: annotate or drop from training'))
        if n and not cats:cats.append(('A','creamy topping, label consistent','keep')) if src=='private' else cats.append(('D','no topping, label consistent in the inspected sample','keep after a full visual pass'))
        for c in cats:
            rows.append([sp,f,src,'yes' if aug else 'no',fr if fr is not None else '',n,*c]);cnt[(c[0],sp,src,'aug' if aug else 'orig')]+=1
csv.writer(open(H+'/per_image_audit.csv','w',newline='')).writerows([['split','image','source','offline_augmented','frame','gunkan_nori_boxes_now','category','finding','proposed_action'],*rows])
for k,v in sorted(cnt.items()):print(k,v)
u=collections.defaultdict(set)
for r in rows:u[r[6]].add(r[1])
print({k:len(v) for k,v in u.items()})
