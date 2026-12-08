import sys,concurrent.futures,threading,requests
from datetime import datetime,timezone
sys.path.insert(0,'training')
import range_review_common as l
o=l.OUT_RANGE;s,_=l.connect();scope=l.read(o/'scope.json');receipt=l.read(o/'receipt.json');report=l.read(o/'verification.json');l.save(o/'verification_before_external_reconcile.json',report)
anns=l.read(o/'live_review_9568.json');a=[a for a in anns if not a.get('was_cancelled')];assert len(a)==1
r=s.get(l.BASE+'/api/annotations/'+str(a[0]['id'])+'/',timeout=40);r.raise_for_status();assert l.digest(r.json()['result'])==l.digest(a[0]['result'])
old=dict(receipt['9568']);l.save(o/'observed_external_edits'/'9568.json',{'receipt_before':old,'observed_annotations':anns,'note':'Re-viewed current overlay after external server edits: cap/arms and back-right visible leg restored. Preserve these changes; no server write.'})
receipt['9568'].update(result_digest=l.digest(a[0]['result']),external_edit_visually_rechecked=True);l.save(o/'receipt.json',receipt)
intent=l.read(o/'write_intents'/'9568.json');intent['after']=a[0]['result'];intent['external_edit_preserved']=True;l.save(o/'write_intents'/'9568.json',intent)
local=threading.local()
def check(t):
 if not hasattr(local,'s'):
  local.s=requests.Session();local.s.cookies.update(s.cookies);local.s.headers.update(s.headers)
 r=local.s.get(l.BASE+f'/api/tasks/{t}/annotations/',timeout=40);r.raise_for_status();return str(t),l.digest([a['result'] for a in r.json()])
ids=[t for t in scope['target_ids'] if t>18700]
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:hashes=dict(pool.map(check,ids))
l.save(o/'cutoff_reference.json',{'captured_at_utc':datetime.now(timezone.utc).isoformat(),'max_task_id_inclusive':18700,'hashes':hashes,'older_baseline_differences':report['after_cutoff_mismatches'],'note':'Read-only snapshot for future preservation checks. Older baseline differences observed before capture; this turn writers enforce id<=18700. No changes made to these tasks.'})
print('EXTERNAL_EDIT_PRESERVED_9568; CUTOFF_REFERENCE',len(hashes),'OLDER_BACKUP_DIFFS',len(report['after_cutoff_mismatches']))
