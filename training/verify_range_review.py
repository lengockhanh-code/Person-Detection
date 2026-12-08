"""Read back reviewed labels and compare every protected task to its backup."""
import concurrent.futures,threading,requests
from datetime import datetime,timezone
import range_review_common as l

if __name__=='__main__':
 out=l.OUT_RANGE;s,_=l.connect();scope=l.read(out/'scope.json');index={r['id']:r for r in l.read(out/'baseline_index.json')}
 receipt=l.read(out/'receipt.json') if (out/'receipt.json').exists() else {};local=threading.local()
 cutoff=l.read(out/'active_scope.json')['max_task_id_inclusive'] if (out/'active_scope.json').exists() else 19179
 cutoff_protected=[tid for tid in scope['target_ids'] if tid>cutoff]
 for tid in cutoff_protected:
  if str(tid) in receipt:
   intent=l.read(out/'write_intents'/f'{tid}.json')
   index[tid]=dict(index[tid],result_sha256=l.digest([intent['after']]))
 cutoff_reference=l.read(out/'cutoff_reference.json') if (out/'cutoff_reference.json').exists() else None
 if cutoff_reference:
  assert cutoff_reference['max_task_id_inclusive']==cutoff
  for tid in cutoff_protected:index[tid]=dict(index[tid],result_sha256=cutoff_reference['hashes'][str(tid)])
 def check(tid):
  if not hasattr(local,'session'):
   local.session=requests.Session();local.session.cookies.update(s.cookies);local.session.headers.update(s.headers)
  r=local.session.get(l.BASE+f'/api/tasks/{tid}/annotations/',timeout=40);r.raise_for_status()
  return tid,l.digest([a['result'] for a in r.json()])==index[tid]['result_sha256']
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  checks=list(pool.map(check,scope['protected_ids']))
  cutoff_checks=list(pool.map(check,cutoff_protected))
 mismatches=[]
 for key,saved in receipt.items():
  assert l.scoped(key) and int(key) not in scope['protected_ids']
  r=s.get(l.BASE+f'/api/annotations/{saved["annotation_id"]}/',timeout=40);r.raise_for_status()
  if l.digest(r.json()['result'])!=saved['result_digest']:mismatches.append(int(key))
 protected_changes=[tid for tid,ok in checks if not ok]
 report={'verified_at_utc':datetime.now(timezone.utc).isoformat(),'target':len(scope['target_ids']),'model_drafts':len(list((out/'proposals').glob('*.json'))),'visually_reviewed_and_saved':len(receipt),
  'changed':sum(bool(v.get('changed')) for v in receipt.values()),'kept_unchanged':sum(not v.get('changed') for v in receipt.values()),
  'remaining_visual_review':len(scope['target_ids'])-len(receipt),'protected_checked':len(checks),'protected_changed_since_backup':[tid for tid,ok in checks if not ok],
  'reviewed_readback_mismatches':mismatches,'complete':len(receipt)==len(scope['target_ids']) and not mismatches and not protected_changes}
 l.save(out/'verification.json',report);l.save(out/'status.json',report)
 active_ids=[tid for tid in scope['target_ids'] if tid<=cutoff]
 report.update(active_max_task_id=cutoff,active_target=len(active_ids),active_reviewed=sum(str(tid) in receipt for tid in active_ids),active_remaining=sum(str(tid) not in receipt for tid in active_ids),after_cutoff_checked=len(cutoff_checks),after_cutoff_mismatches=[tid for tid,ok in cutoff_checks if not ok])
 if cutoff_reference:report.update(after_cutoff_reference_time=cutoff_reference['captured_at_utc'],after_cutoff_older_baseline_differences=cutoff_reference['older_baseline_differences'])
 l.save(out/'verification.json',report);l.save(out/'status.json',report)
 l.save(out/'remaining_visual_review.json',[tid for tid in scope['target_ids'] if str(tid) not in receipt])
 print(report,flush=True)
