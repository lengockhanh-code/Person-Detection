"""Resumable local drafts using exactly one user-supplied YOLO26-L checkpoint."""
import csv,hashlib,time
from PIL import Image
import torch
from ultralytics import YOLO
import range_review_common as l

if __name__=='__main__':
 out=l.OUT_RANGE;scope=l.read(out/'scope.json');modelpath=l.ROOT/scope['model'];assert hashlib.sha256(modelpath.read_bytes()).hexdigest()==scope['model_sha256']
 torch.set_num_threads(4);model=YOLO(str(modelpath));assert model.model.yaml.get('scale')=='l'
 target=set(scope['target_ids']);priority=[]
 for name in ['A_anh_sot_nguoi.csv','B_box_nghi_sai_vat_the.csv']:
  path=l.ROOT/'reports/kiem_tra_nhan_nguoi_v2'/name
  if path.exists():
   with path.open(encoding='utf-8-sig') as f:priority.extend(int(r['task']) for r in csv.DictReader(f) if int(r['task']) in target)
 order=list(dict.fromkeys(priority+sorted(target)));done=0;started=time.time()
 for tid in order:
  assert l.scoped(tid);dest=out/'proposals'/f'{tid}.json'
  if dest.exists():continue
  rec=l.read(out/'baseline'/f'{tid}.json');imagepath=l.OUT/rec['image'];assert hashlib.sha256(imagepath.read_bytes()).hexdigest()==rec['sha256']
  im=Image.open(imagepath).convert('RGB');assert im.size==(rec['width'],rec['height'])
  pred=model.predict(im,imgsz=1280,conf=.20,iou=.6,classes=[0],device='cpu',verbose=False,max_det=300)[0]
  bb=[{'id':f'm{i}','xyxy':b.xyxy[0].tolist(),'score':float(b.conf[0])} for i,b in enumerate(pred.boxes)]
  l.save(dest,{'task_id':tid,'model_sha256':scope['model_sha256'],'image_sha256':rec['sha256'],'baseline_result_digest':rec['result_digest'],'boxes':bb,'visual_reviewed':False})
  done+=1
  if done%20==0 or done==1:
   status={'generated':len(list((out/'proposals').glob('*.json'))),'target':len(target),'last_task':tid,'elapsed_this_pass_s':round(time.time()-started),'scope':'Local drafts only; never writes Label Studio annotations'}
   l.save(out/'inference_progress.json',status);print(status,flush=True)
