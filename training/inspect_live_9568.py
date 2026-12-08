import sys
sys.path.insert(0,'training')
import range_review_common as l
from PIL import Image,ImageDraw
s,_=l.connect();o=l.OUT_RANGE
r=s.get(l.BASE+'/api/tasks/9568/annotations/',timeout=40);r.raise_for_status();anns=r.json();l.save(o/'live_review_9568.json',anns)
rec=l.read(o/'baseline'/'9568.json');rec['annotations']=anns
bb=l.existing_boxes(rec);print('LIVE_BOXES_9568',bb)
im=Image.open(l.OUT/rec['image']).convert('RGB');d=ImageDraw.Draw(im)
for b in bb:d.rectangle(b['xyxy'],outline='lime',width=3);d.text((b['xyxy'][0],b['xyxy'][1]),b['id'],fill='red')
im.save(o/'details'/'9568_live.jpg',quality=96)
