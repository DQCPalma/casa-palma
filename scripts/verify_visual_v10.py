from pathlib import Path
import json,re,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v10'
assert json.loads((O/'verification.json').read_text())['all_passed']
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==tuple(row['resolution']);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
for url in re.findall(r'(?:src|href)="([^"]+)"',(O/'index.html').read_text(encoding='utf-8')):
 assert (O/url).exists(),url
assert (R/'model/blender/Casa_Palma_Master_v09.blend').exists()
assert (R/'model/blender/Casa_Palma_Master_v10.blend').stat().st_size>100000
print('v10 geometry, three rendered files/hashes, gallery links and preserved masters: OK')
