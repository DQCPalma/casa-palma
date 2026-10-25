from pathlib import Path
import json,re,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v12'
note='''
## 25-10-2026 — v12: canteiros integrados no topo do bloco

Cliente pede bloco contínuo encostado aos três limites, com canteiros laterais/traseiro apenas no topo. Executados volumes exteriores nas faixas24cm laterais e20cm traseira, até ao perímetro3,88×2,60m. Superfície da terra a3,98m, bordo a4,03m: desnível visível5cm verificado. Vegetação lateral remapeada para nascer neste nível e subir cerca20cm acima do bordo; vegetação traseira alta mantida junto à parede2,50m. Preservados piscina, almofadas na faixa40cm, banco único, espreguiçadeira lateral e janelas. Não inferidas alturas das paredes laterais: o bloco chega aos planos-limite do terraço. Volumes são envelope visual, não solução maciça estrutural; raiz, substrato, drenagem, impermeabilização e cargas pendentes. Masterv11 preservado; três previews Cycles1080p executados na v12.
'''
for name in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/name;s=p.read_text(encoding='utf-8')
 if 'v12: canteiros integrados' not in s:p.write_text(s+note,encoding='utf-8')
(R/'docs/POOL_V12.md').write_text('# Piscina v12\n'+note+'\nReproduzir sobre Masterv11: blender_pool_v12.py e blender_render_v12.py. Referência visual: assets/pool/reference/projecto piscina.png. A linguagem de bloco integrado foi aproximada; água, vegetação e iluminação ainda não equivalem ao fotorealismo da referência.\n',encoding='utf-8')
(R/'history/summaries/2026-10-25-pool-v12.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v12']={'master':'model/blender/Casa_Palma_Master_v12.blend','geometry':json.loads((O/'geometry.json').read_text()),'status':'visual_proposal_construction_pending'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
html=(R/'model/visual-v11/index.html').read_text(encoding='utf-8').replace('v11','v12').replace('V11','V12').replace('REVISÃO 11','REVISÃO 12')
html=html.replace('Um patamar para descansar','Canteiros integrados no bloco')
html=re.sub(r'<p class="note">.*?</p>','<p class="note">Canteiros no topo do bloco contínuo: terra 5cm abaixo do bordo da piscina. Laterais24cm; traseira20cm; faixa de assento40cm preservada. Os5cm são o desnível visível, não a profundidade para raízes. Construção, drenagem e impermeabilização por validar.</p>',html)
html=html.replace('../visual-v10/index.html','../visual-v11/index.html').replace('Comparar v10','Comparar v11')
(O/'index.html').write_text(html,encoding='utf-8')
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==(1920,1080);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
for link in re.findall(r'(?:src|href)="([^"]+)"',html):assert (O/link).exists(),link
print('v12 gallery links and three render hashes verified')
