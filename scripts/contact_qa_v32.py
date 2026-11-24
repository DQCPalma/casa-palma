from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json
r=Path.cwd();o=r/'model/visual-v32';vs=json.loads((o/'views.json').read_text());done=[v for v in vs if (o/'previews'/f"{v['id']}.jpg").exists()]
for start in range(0,len(done),8):
 batch=done[start:start+8];im=Image.new('RGB',(1200,((len(batch)+1)//2)*360),'#eeeae3');d=ImageDraw.Draw(im)
 for j,v in enumerate(batch):
  x=j%2*600;y=j//2*360;p=o/'previews'/f"{v['id']}.jpg";im.paste(ImageOps.contain(Image.open(p),(600,337)),(x,y));d.text((x+5,y+340),v['id'],fill='black')
 im.save(o/f'qa-{start//8}.jpg')
