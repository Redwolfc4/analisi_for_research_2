import json,sys
from ultralytics import YOLO
import numpy as np
if __name__=="__main__":
    B="runs/sushi/";o={}
    for n in("E10_gunkan_nori_expansion","E11_control","E11_B_hard_negative_200"):
        for sp in("val","test"):
            r=YOLO(B+n+"/weights/best.pt").val(data="/tmp/claude-1000/s/074184720902/scratchpad/final/v9.yaml",split=sp,imgsz=640,batch=4,workers=0,plots=(sp=="val"),verbose=False,project="/tmp/claude-1000/s/074184720902/scratchpad/final/val",name=n+sp,exist_ok=True)
            b=r.box;d=dict(P=b.mp*100,R=b.mr*100,F1_of_means=200*b.mp*b.mr/(b.mp+b.mr),mean_F1=float(np.mean(b.f1))*100,mAP50=b.map50*100,mAP5095=b.map*100,peak_conf=float(np.argmax(b.f1_curve.mean(0))/999))
            print(n,sp,{k:round(float(v),3) for k,v in d.items()})
            o[n+sp]={r.names[int(c)]:[round(float(x),3) for x in(b.p[i],b.r[i],b.f1[i],b.ap50[i])] for i,c in enumerate(b.ap_class_index)}
            if sp=="val" and "E11_B" in n:
                M=r.confusion_matrix.matrix;N=list(r.names.values())+['background']
                for c in(8,10,11,13):print('true',N[c],{N[i]:int(M[i,c]) for i in range(22) if M[i,c]})
                print('pred gunkan',{N[j]:int(M[13,j]) for j in range(22) if M[13,j]});print('PR',{k:v for k,v in o[n+sp].items() if k[:5] in('aburi','tilap','gunka')})
                print('val classes missing',[x for x in r.names.values() if x not in o[n+sp]])
            if sp=="test":print('missing in test',[x for x in r.names.values() if x not in o[n+sp]])
    json.dump(o,open('/tmp/claude-1000/s/074184720902/scratchpad/final/cmp.json','w'))
