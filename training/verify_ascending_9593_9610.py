"""Read back the current ascending batch only; never writes remote annotations."""
from datetime import datetime, timezone
import range_review_common as l
s,_=l.connect();rr=l.read(l.OUT_RANGE/'receipt.json');checked=[];mismatches=[]
for tid in range(9593,9611):
 rec=rr[str(tid)];r=s.get(l.BASE+f'/api/annotations/{rec["annotation_id"]}/',timeout=30);r.raise_for_status()
 if l.digest(r.json()['result'])!=rec['result_digest']:mismatches.append(tid)
 checked.append(tid)
l.save(l.OUT_RANGE/'ascending_9593_9610_verification.json',{'verified_at_utc':datetime.now(timezone.utc).isoformat(),'checked':checked,'mismatches':mismatches,'remote_writes':0})
print({'checked':len(checked),'mismatches':mismatches})
