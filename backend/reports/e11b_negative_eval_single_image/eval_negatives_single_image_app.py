import sys,os,json
ROOT="/run/media/salahudin/New Volume/github/analisi_for_research_2"
sys.path.insert(0,ROOT); os.chdir(ROOT)
import cv2, numpy as np
from ultralytics import YOLO
from backend.machine_learning.yolo_service import YoloInferenceService
from backend.machine_learning.calorie_service import CalorieEstimationService
D=ROOT+"/backend/data/sushi_v9_hard_negative_curated"
SETS=[("dev","hard_negative_dev"),("historical","test_hard_negative_historical"),("fresh","test_hard_negative_fresh")]
m=YOLO(ROOT+"/backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt")
ys=YoloInferenceService.get_instance(); cs=CalorieEstimationService.get_instance()
print("service ckpt",ys.checkpoint_sha256[:12])
out={}
for tag,folder in SETS:
    imgs=sorted(os.listdir(f"{D}/{folder}/images"))
    for f in imgs:
        p=f"{D}/{folder}/images/{f}"; rec={"set":tag}
        for th in (0.25,0.30):
            r=m.predict(p,conf=th,iou=0.55,imgsz=640,verbose=False)[0]
            rec[f"direct_{th}"]=[(int(b.cls)+1,r.names[int(b.cls)],round(float(b.conf),4)) for b in r.boxes]
        img=cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
        rec["size"]=img.shape[:2]
        for th in (0.25,0.30):
            for auto in (False,True):
                det,_,diag=ys.predict(image_bgr=img,conf_thresh=th,iou_thresh=0.55,auto_mode=auto,return_diagnostics=True)
                plate=cs.process_plate(raw_detections=det,method="B2",iou_thresh=0.55,containment_thresh=0.40)
                s=plate["summary"]
                kcal=getattr(s,"total_calories",None) if not isinstance(s,dict) else s.get("total_calories")
                rec[f"app_{th}_auto{int(auto)}"]=dict(strategy=diag["strategy"],dets=[(d["class_id"]+1,d["class_name"],d["confidence"]) for d in det],summary=(s.model_dump() if hasattr(s,"model_dump") else (s if isinstance(s,dict) else vars(s))))
        out[f]=rec
        print(tag,f,rec["size"],"d25",rec["direct_0.25"],"d30",rec["direct_0.3"],"| app30 auto:",rec["app_0.3_auto1"]["strategy"],rec["app_0.3_auto1"]["dets"],flush=True)
json.dump(out,open("/tmp/claude-1000/s/961666310939/scratchpad/r2008/neg.json","w"),indent=1,default=str)
