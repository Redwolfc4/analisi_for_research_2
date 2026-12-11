import sys,os,json,hashlib
ROOT="/run/media/salahudin/New Volume/github/analisi_for_research_2"; sys.path.insert(0,ROOT); os.chdir(ROOT)
import cv2,numpy as np
from ultralytics import YOLO
from backend.machine_learning.calorie_service import CalorieEstimationService
cs=CalorieEstimationService.get_instance()
D=ROOT+"/backend/data/sushi_v9_hard_negative_curated"; S="/tmp/claude-1000/s/961666310939/scratchpad/r2014"
names=open(D+"/data.yaml").read().split("names:")[1]
y=S+"/d.yaml"; open(y,"w").write(f"path: {D}\ntrain: train/images\nval: valid/images\ntest: test_internal/images\nnc: 21\nnames:{names}")
M={"E10":"E10_gunkan_nori_expansion","E11_control":"E11_control","E11_B":"E11_B_hard_negative_200"}
out={}
for mid,run in M.items():
    w=f"{ROOT}/backend/runs/sushi/{run}/weights/best.pt"; sha=hashlib.sha256(open(w,'rb').read()).hexdigest()[:12]
    m=YOLO(w); o={"sha":sha}
    for split in ["val","test"]:
        r=m.val(data=y,split=split,imgsz=640,batch=16,workers=0,device=0,verbose=False,plots=False,project=S+"/runs",name=f"{mid}_{split}",exist_ok=True)
        p,rc=float(r.box.mp),float(r.box.mr)
        pc={int(c):float(r.box.ap50[i]) for i,c in enumerate(r.box.ap_class_index)}
        o[split]=dict(P=p*100,R=rc*100,F1=200*p*rc/(p+rc),mAP50=float(r.box.map50)*100,mAP=float(r.box.map)*100,gn_ap50=pc.get(13,None))
    for th in (0.25,0.30):
        for st,fd in [("dev","hard_negative_dev"),("historical","test_hard_negative_historical"),("fresh","test_hard_negative_fresh")]:
            ph=bx=gn=0; kc=0.0
            for f in sorted(os.listdir(f"{D}/{fd}/images")):
                r=m.predict(f"{D}/{fd}/images/{f}",conf=th,iou=0.55,imgsz=640,verbose=False)[0]
                det=[dict(bbox=[float(v) for v in b.xyxy[0]],class_id=int(b.cls),class_name=r.names[int(b.cls)],confidence=float(b.conf)) for b in r.boxes]
                if det:
                    ph+=1; bx+=len(det); gn+=sum(1 for x in det if x["class_id"]==13)
                    sm=cs.process_plate(raw_detections=det,method="B2",iou_thresh=0.55,containment_thresh=0.40)["summary"]; kc+=(sm["total_estimated_kcal"] if isinstance(sm,dict) else sm.total_estimated_kcal)
            o[f"neg_{st}_{th}"]=dict(photos=ph,boxes=bx,gunkan=gn,kcal=round(kc,2))
    out[mid]=o; print(mid,json.dumps(o),flush=True)
json.dump(out,open(S+"/abl.json","w"),indent=1)
