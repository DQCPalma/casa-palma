"""Verify delivery completeness, CAD widths and actual encoded image dimensions/hashes."""
import json,hashlib,re
from pathlib import Path
from urllib.parse import unquote
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08'
views=json.loads((O/'views.json').read_text(encoding='utf-8'));records=json.loads((O/'render-log.json').read_text(encoding='utf-8'))
assert len(views)>=26
rooms={}
for v in views:
 rooms[v['room']]=rooms.get(v['room'],0)+1
 with Image.open(O/'previews'/(v['id']+'.jpg')) as im:assert im.size==(1920,1080)
assert all(n>=2 for n in rooms.values()),rooms
for row in records:
 p=R/row['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],str(p)
 with Image.open(p) as im:assert list(im.size)==row['resolution']
 if row['original_png']:
  with Image.open(R/row['original_png']) as im:assert im.size==(3840,2160)
cad={w['id']:w for w in json.loads((R/'model/architecture-v04/parameters.json').read_text())['windows']}
windows=json.loads((O/'windows.json').read_text())
assert not windows['equal_width_unresolved']
for w in windows['windows']:assert abs(w['width']-cad[w['id']]['width'])<.00002,w
geo=json.loads((O/'verification.json').read_text());assert geo['all_passed']
for folder in (R/'model/visual-v07',O):
 page=(folder/'index.html').read_text(encoding='utf-8')
 for link in re.findall(r'(?:href|src)="([^"]+)"',page):
  if not link.startswith(('http','#')):assert (folder/unquote(link)).exists(),link
four=[r for r in records if r['resolution']==[3840,2160]]
assert len(four)>=6,len(four)
print(f'PASS: {len(views)} previews, {len(rooms)} room groups, {len(four)} native 4K studies; CAD widths, measured geometry, hashes and gallery links checked')
