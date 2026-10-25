"""Unaltered Blender thumbnails and client reference comparison, for visual review."""
from pathlib import Path
from PIL import Image,ImageDraw
import json
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08'
views=json.loads((O/'views.json').read_text(encoding='utf-8'));sheet=Image.new('RGB',(1600,((len(views)+3)//4)*250),(242,239,231));draw=ImageDraw.Draw(sheet)
for i,v in enumerate(views):
 im=Image.open(O/'previews'/(v['id']+'.jpg'));im.thumbnail((390,220));x=(i%4)*400;y=(i//4)*250;sheet.paste(im,(x,y));draw.text((x+8,y+223),v['id'],fill=(25,45,35))
sheet.save(O/'contact-sheet.jpg',quality=90)
ref=Image.open(R/'assets/pool/reference/projecto piscina.png').convert('RGB');new=Image.open(O/'4k/pool-reference.jpg');out=Image.new('RGB',(1920,600),(242,239,231));d=ImageDraw.Draw(out)
for i,im in enumerate((ref,new)):
 im.thumbnail((950,540));out.paste(im,(i*960,30));d.text((i*960+15,575),'REFERENCE CLIENT' if i==0 else 'BLENDER V08 - VISUAL PROPOSAL',fill=(25,45,35))
out.save(O/'pool-comparison.jpg',quality=94)
