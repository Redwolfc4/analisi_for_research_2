import sys,json
from ultralytics import YOLO
if __name__=="__main__":
    w,out=sys.argv[1:3];R={}
    for tag,iou in(("default_iou0.7",0.7),("sens_iou0.6",0.6)):
        r=YOLO(w).val(data="backend/data/sushi_v10_gap30_split/data.yaml",split="test",imgsz=640,batch=16,conf=0.001,iou=iou,workers=0,plots=False,verbose=False,project="/tmp/claude-1000/s/074184720902/scratchpad/final/val",exist_ok=True).box
        R[tag]=dict(P=r.mp*100,R=r.mr*100,F1=200*r.mp*r.mr/(r.mp+r.mr),mAP50=r.map50*100,mAP5095=r.map*100,per_class={int(c):float(a)*100 for c,a in zip(r.ap_class_index,r.ap)})
        print(tag,{k:round(v,2) for k,v in R[tag].items() if k!='per_class'})
    json.dump(R,open(out,'w'),indent=1)
