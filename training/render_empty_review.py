"""Render four original empty-label candidates for direct visual inspection."""
import argparse
from PIL import Image, ImageDraw, ImageFont
import range_review_common as l

p=argparse.ArgumentParser();p.add_argument('start',type=int);p.add_argument('--count',type=int,default=4);p.add_argument('--detail',action='store_true');a=p.parse_args()
ids=l.read(l.OUT_RANGE/'empty_candidates.json')[a.start:a.start+a.count]
assert a.count<=4
sheet=Image.new('RGB',((1400,1460) if a.detail else (1920,1140)),'white');d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24)
for i,t in enumerate(ids):
 r=l.read(l.OUT_RANGE/'baseline'/f'{t}.json');im=Image.open(l.OUT/r['image']).convert('RGB');im.thumbnail((960,540))
 if a.detail:
  im=Image.open(l.OUT/r['image']).convert('RGB').crop((1500,0,1850,350)).resize((700,700));x=(i%2)*700;y=(i//2)*730
 else:x=(i%2)*960;y=(i//2)*570
 sheet.paste(im,(x,y+30));d.text((x+8,y+2),f'TASK {t} | '+('CROP [1500,0,1850,350]' if a.detail else 'ORIGINAL'),font=font,fill='black')
folder=l.OUT_RANGE/'empty_review';folder.mkdir(exist_ok=True)
sheet.save(folder/f'{a.start:04d}{"_detail" if a.detail else ""}.jpg',quality=96)
l.save(folder/f'{a.start:04d}.json',ids)
print(ids)
