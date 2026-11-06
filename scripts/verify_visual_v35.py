from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json,hashlib,collections
r=Path(__file__).resolve().parents[1];o=r/'model/visual-v35';vs=json.loads((o/'views.json').read_text(encoding='utf-8-sig'));done=[v for v in vs if (o/'previews'/f"{v['id']}.jpg").exists()]
for start in range(0,len(done),8):
 batch=done[start:start+8];im=Image.new('RGB',(1600,((len(batch)+1)//2)*475),'#eeeae3');d=ImageDraw.Draw(im)
 for j,v in enumerate(batch):
  x=j%2*800;y=j//2*475;p=o/'previews'/f"{v['id']}.jpg";im.paste(ImageOps.contain(Image.open(p),(800,450)),(x,y));d.text((x+8,y+455),v['id'],fill='black')
 im.save(o/f'contact-{start//8+1}.jpg',quality=90)
print('Images completed',len(done),'/38')
if len(done)==38:
 logs=json.loads((o/'render-log.json').read_text(encoding='utf-8-sig'));assert len(logs)==38
 for v in logs:
  p=r/v['file'];assert Image.open(p).size==(1920,1080);assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'];assert v['device']=='OPTIX'
 print('Verified 38 Full HD files and hashes',dict(collections.Counter(v['room'] for v in vs)))
