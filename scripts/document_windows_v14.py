from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v14'
note='''
## 25-10-2026 — v14: cinco janelas com altura e peitoril da cozinha

Pedido aplicado à fachada oposta ao terraço: P1_V06/V12/V13/V07/V10 com altura0,88m, peitoril1,07m e topo1,95m sobre o piso. LargurasCAD preservadas conforme decisão anterior expressa. Verificados os vértices das cinco caixilharias, não apenas parâmetros. Piscina e restantes elementos do duplex mantidos. Masterv13 preservado, novo Masterv14; previews Cycles de fachada e cozinha executados. Cotas relativas ao modelo, sem validação de obra.
'''
for name in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/name;s=p.read_text(encoding='utf-8')
 if 'v14: cinco janelas' not in s:p.write_text(s+note,encoding='utf-8')
(R/'history/summaries/2026-10-25-windows-v14.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v14']={'master':'model/blender/Casa_Palma_Master_v14.blend','geometry':json.loads((O/'geometry.json').read_text()),'status':'client_vertical_alignment_verified_in_model'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><title>Casa Palma v14</title><style>body{background:#eee9df;color:#203b32;font:18px system-ui;margin:40px auto;max-width:1400px}img{width:100%}a{color:inherit}h1{font:44px Georgia}</style><h1>Janelas alinhadas · v14</h1><p>Cinco janelas: altura88cm · base1,07m · topo1,95m. LargurasCAD mantidas. Previews Cycles.</p><p><a href="../blender/Casa_Palma_Master_v14.blend">Master Blender v14</a> · <a href="../visual-v13/index.html">Duplex e piscina</a></p><img src="previews/facade-windows.jpg"><p>Fachada oposta ao terraço</p><img src="previews/kitchen-a.jpg"><p>Cozinha — base alinhada ao balcão de madeira</p>''',encoding='utf-8')
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==(1920,1080);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
print('v14 documentation and render hashes verified')
