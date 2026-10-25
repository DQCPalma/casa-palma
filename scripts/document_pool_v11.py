from pathlib import Path
import json,re,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v11'
note='''
## 25-10-2026 — v11: almofadas posteriores, faixa40cm mantida

Cliente cancela a espreguiçadeira posterior e escolhe puffs/almofadas sem aumentar a faixa de40cm. Aplicadas três almofadas de assento autorais72×36×11cm, com costura e enchimento, cabimento verificado nas malhas. Mantidos banco único, espreguiçadeira lateral, piscina, janelas e vegetação. Resolvida a decisão de implantação pendente na v10; validação construtiva geral permanece pendente. Masterv10 preservado; Masterv11 e três previews Cycles1080p executados.
'''
for path in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/path;s=p.read_text(encoding='utf-8')
 if 'v11: almofadas posteriores' not in s:p.write_text(s+note,encoding='utf-8')
(R/'docs/POOL_V11.md').write_text('# Piscina v11\n'+note+'\nReprodução: abrir Masterv10; executar blender_pool_v11.py e blender_render_v11.py. Almofadas são propostas de mobiliário à medida; não especificação comercial.\n',encoding='utf-8')
(R/'history/summaries/2026-10-25-pool-v11.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v11']={'master':'model/blender/Casa_Palma_Master_v11.blend','rear_seating_decision':'confirmed_client_fitted_cushions_keep_40cm','geometry':json.loads((O/'geometry.json').read_text()),'overall_status':'pending_construction_validation'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
html=(R/'model/visual-v10/index.html').read_text(encoding='utf-8').replace('v10','v11').replace('V10','V11').replace('REVISÃO 10','REVISÃO 11')
html=re.sub(r'<p class="note">.*?</p>','<p class="note">Faixa posterior de40cm mantida: três almofadas de assento72×36×11cm. A segunda espreguiçadeira foi cancelada pelo cliente; mantém-se a lateral. As soluções construtivas continuam propostas a validar.</p>',html)
html=html.replace('../visual-v09/index.html','../visual-v10/index.html').replace('Comparar v09','Comparar v10')
(O/'index.html').write_text(html,encoding='utf-8')
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==(1920,1080);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
for link in re.findall(r'(?:src|href)="([^"]+)"',html):assert (O/link).exists(),link
print('v11 documentation, gallery links and three rendered file hashes verified')
