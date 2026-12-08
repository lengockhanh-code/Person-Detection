"""Publish only visually reviewed decisions against the fresh range baseline."""
import range_review_common as l

if __name__=='__main__':
 out=l.OUT_RANGE;assert (out/'prepare_complete.json').exists()
 scope=l.read(out/'scope.json');allowed=set(scope['target_ids']);protected=set(scope['protected_ids'])
 s,_=l.connect();decisions=l.read(out/'decisions.json');rp=out/'receipt.json';receipt=l.read(rp) if rp.exists() else {}
 for key,decision in decisions.items():
  tid=int(key);assert l.scoped(tid) and tid in allowed and tid not in protected and decision['visual_reviewed'] is True
  if key in receipt:continue
  assert l.writable_task(tid),'Task exceeds current user-authorized review cutoff'
  rec=l.read(out/'baseline'/f'{tid}.json');assert decision['baseline_result_digest']==rec['result_digest']
  prop=l.read(out/'proposals'/f'{tid}.json');assert prop['image_sha256']==rec['sha256']
  bb=l.existing_boxes(rec) if decision['use']=='existing' else prop['boxes']
  bb=[dict(b) for b in bb if b['id'] not in decision.get('remove',[])]
  for b in bb:
   if b['id'] in decision.get('replace',{}):b['xyxy']=decision['replace'][b['id']]
  bb += [{'id':f'manual{i}','xyxy':xy} for i,xy in enumerate(decision.get('add',[]))]
  results=[];w=rec['width'];h=rec['height']
  for b in bb:
   x1,y1,x2,y2=b['xyxy'];assert 0<=x1<x2<=w and 0<=y1<y2<=h
   results.append({'id':f'r{tid}_{b["id"]}'.replace(':','_'),'from_name':'label','to_name':'image','type':'rectanglelabels','original_width':w,'original_height':h,'image_rotation':0,'value':{'x':x1/w*100,'y':y1/h*100,'width':(x2-x1)/w*100,'height':(y2-y1)/h*100,'rotation':0,'rectanglelabels':['person']}})
  r=s.get(l.BASE+f'/api/tasks/{tid}/',timeout=40);r.raise_for_status();live=r.json();assert live['project']==34
  assert l.digest([a['result'] for a in live['annotations']])==rec['result_digest'],'Concurrent edit; preserve user changes'
  _,_,sha=l.image_for_task(s,live);assert sha==rec['sha256']
  anns=[a for a in live['annotations'] if not a.get('was_cancelled')];assert len(anns)==1
  aid=anns[0]['id'];unchanged=decision['use']=='existing' and not any(decision.get(k) for k in ['remove','replace','add'])
  if unchanged:results=anns[0]['result']
  l.save(out/'write_intents'/f'{tid}.json',{'before':live['annotations'],'after':results,'decision':decision})
  if not unchanged:
   r=s.patch(l.BASE+f'/api/annotations/{aid}/',json={'result':results},timeout=40);r.raise_for_status()
  r=s.get(l.BASE+f'/api/annotations/{aid}/',timeout=40);r.raise_for_status();assert l.digest(r.json()['result'])==l.digest(results)
  receipt[key]={'annotation_id':aid,'boxes':len(results),'result_digest':l.digest(results),'visual_reviewed':True,'changed':not unchanged};l.save(rp,receipt)
  print('REVIEWED_AND_SAVED',tid,len(results),flush=True)
