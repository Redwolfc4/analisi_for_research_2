# photo-level gunkan_nori false detections, all models, 0.25 and 0.30
import os,sys,json
from ultralytics import YOLO
D="data/sushi_v9_hard_negative_curated/";out={}
for n,w in json.loads(sys.argv[1]).items():
    m=YOLO(w)
    for th in(.25,.30):
        for st,fd in(("dev","hard_negative_dev"),("hist","test_hard_negative_historical"),("new","test_hard_negative_fresh")):
            fs=sorted(os.listdir(D+fd+"/images"));g=b=a=t=0
            for f in fs:
                c=[int(x) for x in m.predict(f"{D}{fd}/images/{f}",conf=th,iou=.55,imgsz=640,verbose=False)[0].boxes.cls]
                k=c.count(13);b+=k;g+=k>0;a+=len(c)>0;t+=len(c)
            print(n,th,st,len(fs),'photos_gn',g,'boxes_gn',b,'kcal_gn',round(b*33.61,2),'photos_any',a,'boxes_any',t)
