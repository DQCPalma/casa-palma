from pathlib import Path
import json,re,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v13'
note='''
## 25-10-2026 — v13: duplex integrado e janela da cozinha alinhada ao balcão

Confirmada presença dos338objetos da piscina v12 na cena principal CP_MASTER_V13_DUPLEX, através da coleção partilhada do Piso1. Produzidas vistas Cycles do terraço integrado, duplex global e cozinha. Não se trata apenas da cena isolada de inspeção. Janela P1_V06 junto ao balcão de madeira: base ajustada ao tampo existente, z3,87m/1,07m acima do piso; topo mantido1,95m; altura resultante0,88m. LarguraCAD mantida. Restantes janelas mantêm60cm: não foram abrangidas por este alinhamento específico à cozinha. Altura do balcão medida no modelo, não validada por levantamento. Masterv12 preservado; novo Masterv13. Integração visual confirmada, sem declarar validação estrutural ou arquitetónica final.
'''
for name in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/name;s=p.read_text(encoding='utf-8')
 if 'v13: duplex integrado' not in s:p.write_text(s+note,encoding='utf-8')
(R/'docs/DUPLEX_V13.md').write_text('# Duplex v13\n'+note+'\nReprodução: Masterv12 → blender_duplex_v13.py → blender_render_v13.py.\n',encoding='utf-8')
(R/'history/summaries/2026-10-25-duplex-v13.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v13']={'master':'model/blender/Casa_Palma_Master_v13.blend','geometry':json.loads((O/'geometry.json').read_text()),'status':'integrated_visual_model_pending_validation'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
html=(R/'model/visual-v12/index.html').read_text(encoding='utf-8').replace('v12','v13').replace('V12','V13').replace('REVISÃO 12','REVISÃO 13').replace('POOL_V13.md','DUPLEX_V13.md')
html=html.replace('Canteiros integrados no bloco','Piscina integrada no duplex')
html=re.sub(r'<p class="note">.*?</p>','<p class="note">Janela da cozinha alinhada ao tampo do balcão: base1,07m, topo1,95m, altura88cm. Piscina v12 presente na cena principal do duplex. Previews de integração; validação construtiva pendente.</p>',html)
html=html.replace('../visual-v11/index.html','../visual-v12/index.html').replace('Comparar v11','Comparar v12')
for a,b in [('pool-front','terrace-integrated'),('pool-top','duplex-overview'),('pool-detail','kitchen-a')]:html=html.replace(a,b)
html=html.replace('Banco único, patamar e parede vegetal','Piscina no terraço do duplex').replace('Implantação superior','Vista global dos dois pisos').replace('Espreguiçadeira e acesso','Janela alinhada ao balcão')
html=html.replace('As restantes divisões e janelas mantêm a revisão v09.','As restantes janelas mantêm60cm de altura.').replace('Cena de inspeção com chão neutro;','Cenas do duplex integrado;')
(O/'index.html').write_text(html,encoding='utf-8')
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==(1920,1080);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
for link in re.findall(r'(?:src|href)="([^"]+)"',html):assert (O/link).exists(),link
print('v13 gallery and three render hashes verified')
