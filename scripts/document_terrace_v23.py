from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v23'
records=json.loads((O/'render-log.json').read_text());assert len(records)==3
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
labels={'lounge-planter':'Canteiro atrás do banco em L','pool-connection':'Ligação à piscina','glass-side':'Faixa junto ao vidro — sem espreguiçadeira'}
head=(R/'model/visual-v22/index.html').read_text(encoding='utf-8').split('<main>')[0].replace('v22','v23').replace('V22','V23').replace('Pedra, sombra e vegetação','Um canteiro contínuo').replace('Bloco e canteiro prolongados junto ao vidro, pavimento de pedra, espreguiçadeira, chapéu de sol e lanternas.','Canteiro junto ao vidro e atrás do banco em L, ligado à piscina. Sem espreguiçadeira nem chapéu de sol.')
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{labels[r["id"]]} · PREVIEW Cycles 1920 × 1080</figcaption></figure>' for r in records)
(O/'index.html').write_text(head+'<main>'+cards+'<p class="note">Proposta visual. Profundidade de plantação e solução construtiva por validar. Piscina original preservada.</p></main></html>',encoding='utf-8')
note='''
## 26-10-2026 — Terraço v23: canteiro contínuo em redor do lounge

Pedido do cliente substitui a opção v22 com espreguiçadeira e chapéu de sol: ambos retirados da cena e preservados numa coleção de arquivo. Mantidos pavimento de pedra, bancada, prateleira e lanternas. Mantido o canteiro v22 junto ao vidro.

Novo canteiro com bloco em continuidade, largura nominal 24 cm, atrás do banco em L: faixa nascente X7,74319–7,98319 / Y−5,09–−2,539; retorno X5,48319–7,74319 / Y−5,09–−4,85; ligação à lateral da piscina X5,48319–5,72319 / Y−5,57–−5,09. Topo Z4,03 e terra Z3,982, como a intenção visual da piscina. Os segmentos tocam e ligam à lateral da piscina; não fecham a parede do barbecue nem o acesso envidraçado. A faixa segue as costas do banco, não todo o limite exterior da laje.

Banco e almofadas deslocados 20 cm para dentro (−X), mantendo dimensões. Retirados vasos antigos do lounge e substituídos por plantação no canteiro, com luzes de acento. Geometria original da piscina preservada por hash antes/depois. Canal de plantação superficial é representação visual; profundidade radicular, drenagem, estrutura e construção continuam pendentes, não aprovadas para obra.

Master v23 independente, originais preservados. Três previews Blender Cycles/OptiX 1920×1080, 64 samples, verificadas por dimensões e SHA256. Sem declaração de render final ou equivalência fotográfica. Scripts blender_terrace_v23.py e blender_render_v23.py.
'''
for rel in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/rel;p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n'+note,encoding='utf-8')
(R/'docs/TERRACE_V23.md').write_text('# Terraço v23\n'+note,encoding='utf-8')
(R/'history/summaries/2026-10-26-terrace-v23.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v23']={'master':'model/blender/Casa_Palma_Master_v23.blend','gallery':'model/visual-v23/index.html','status':'visual_study_pending_validation','pool_original_unchanged':True,'sunlounger':False,'umbrella':False,'planter':'glass side and behind L seating, connected to pool side','bench_translation_x_m':-.20};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('v23 documentation and three verified previews')
