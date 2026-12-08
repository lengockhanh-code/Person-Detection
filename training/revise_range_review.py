"""Apply a visually confirmed coordinate correction to an already reviewed task."""
import argparse,copy
from datetime import datetime,timezone
import range_review_common as l
p=argparse.ArgumentParser();p.add_argument('task',type=int);p.add_argument('--index',type=int,required=True);p.add_argument('--xyxy',type=float,nargs=4,required=True);p.add_argument('--note',required=True);a=p.parse_args()
out=l.OUT_RANGE;key=str(a.task);scope=l.read(out/'scope.json');assert l.scoped(a.task) and a.task in scope['target_ids'] and a.task not in scope['protected_ids']
assert l.writable_task(a.task),'Task exceeds current review cutoff'
receipts=l.read(out/'receipt.json');receipt=receipts[key];rec=l.read(out/'baseline'/f'{a.task}.json');s,_=l.connect()
r=s.get(l.BASE+f'/api/tasks/{a.task}/',timeout=40);r.raise_for_status();task=r.json();assert task['project']==34
anns=[v for v in task['annotations'] if not v.get('was_cancelled')];assert len(anns)==1 and anns[0]['id']==receipt['annotation_id']
before=anns[0]['result'];assert l.digest(before)==receipt['result_digest'],'Concurrent manual edit: refuse overwrite'
_,_,sha=l.image_for_task(s,task);assert sha==rec['sha256']
after=copy.deepcopy(before);v=after[a.index]['value'];x1,y1,x2,y2=a.xyxy;w=rec['width'];h=rec['height'];assert 0<=x1<x2<=w and 0<=y1<y2<=h
v.update(x=x1/w*100,y=y1/h*100,width=(x2-x1)/w*100,height=(y2-y1)/h*100)
stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ');l.save(out/'revisions'/f'{a.task}_{stamp}.json',{'before':before,'after':after,'receipt_before':receipt,'note':a.note})
r=s.patch(l.BASE+f'/api/annotations/{receipt["annotation_id"]}/',json={'result':after},timeout=40);r.raise_for_status()
r=s.get(l.BASE+f'/api/annotations/{receipt["annotation_id"]}/',timeout=40);r.raise_for_status();assert l.digest(r.json()['result'])==l.digest(after)
receipt['result_digest']=l.digest(after);receipt['revision_note']=a.note;l.save(out/'receipt.json',receipts)
intent=l.read(out/'write_intents'/f'{a.task}.json');intent['after']=after;l.save(out/'write_intents'/f'{a.task}.json',intent)
print('REVISED_AND_VERIFIED',a.task,a.xyxy)
