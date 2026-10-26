from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v16'
note='''
## 26-10-2026 — v16: janelas do escritório

Corrigidos P1_V09 e P1_V11 para peitoril1,07m, altura88cm e topo1,95m, iguais às janelas sobre os aparadores. LargurasCAD mantidas1,115m e1,585m. Dimensões verificadas nos vértices. Mantida a exceção P1_V10 junto à escada, até ao chão. Piscina e mobiliário v15 preservados; Masterv15 preservado; novo Masterv16 e previews Cycles de escritório/sala.
'''
for path in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/path;s=p.read_text(encoding='utf-8')
 if 'v16: janelas do escritório' not in s:p.write_text(s+note,encoding='utf-8')
(R/'history/summaries/2026-10-26-office-v16.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v16']={'master':'model/blender/Casa_Palma_Master_v16.blend','office_windows':json.loads((O/'geometry.json').read_text()),'status':'model_dimensions_verified'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><title>Casa Palma v16</title><style>body{background:#eee9df;color:#203b32;font:18px system-ui;max-width:1400px;margin:40px auto}img{width:100%}a{color:inherit}</style><h1>Escritório · Janelas corrigidas</h1><p>Base1,07m · altura88cm · topo1,95m. LargurasCAD mantidas. A janela das escadas continua até ao chão.</p><p><a href="../blender/Casa_Palma_Master_v16.blend">Master Blender v16</a> · <a href="../visual-v15/index.html">Galeria de mobiliário</a></p><img src="previews/office-a.jpg"><p>Escritório · preview Cycles</p><img src="previews/living-a.jpg"><p>Sala · preview Cycles</p></html>''',encoding='utf-8')
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==(1920,1080);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
print('v16 documentation and render hashes verified')
