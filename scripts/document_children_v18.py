"""Generate review gallery from executed native Cycles renders and evidence."""
from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v18'
records=json.loads((O/'render-log.json').read_text(encoding='utf-8'))
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{r["id"]} · Cycles / OptiX · {r["resolution"][0]} × {r["resolution"][1]} · preview</figcaption></figure>' for r in records)
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma — Quarto das crianças v18</title><style>body{margin:0;background:#f0e9dc;color:#4a3828;font:17px/1.65 Georgia,serif}header,main{max-width:1300px;margin:auto;padding:38px}h1{font-size:clamp(38px,5vw,72px);font-weight:400;line-height:1.1}small{letter-spacing:.2em}nav{display:flex;gap:25px;flex-wrap:wrap}a{color:inherit}figure{margin:35px 0}img{width:100%;display:block}figcaption{font:13px/2 system-ui;color:#826b53}.note{border-top:1px solid #c6b69f;padding-top:25px}</style><header><small>CASA PALMA / V18</small><h1>Um quarto para crescer</h1><p>Cama em casinha, carvalho, bouclé, tecidos terracota e brinquedos em madeira. Modelação integrada no quarto real do duplex.</p><nav><a href="../blender/Casa_Palma_Master_v18.blend">Abrir master Blender</a><a href="../visual-v15/index.html">Comparar com v15</a><a href="../visual-v17/index.html">Suíte principal</a><a href="../../docs/CHILDREN_V18.md">Detalhes e limitações</a></nav></header><main>'''+cards+'''<p class="note">Previews reais Blender. A arquitetura da fotografia difere da planta: mantivemos os vãos, as paredes e o roupeiro do projeto. Disposição e dimensões do mobiliário são propostas; não são desenhos de fabrico ou validação de segurança infantil. Texturas Poliigon externas, sem redistribuição de assets.</p></main></html>''',encoding='utf-8')
note='''
## 26-10-2026 — Quarto das crianças v18

Referência do cliente: `quarto das crianças.png`. Modelados cama em casinha, berço, dois puffs (bouclé e trama de cordão), prateleiras e livros com capas autorais, peluches/coelhos, cesto entrançado, blocos com tabuleiro, arco-íris, ovelha de baloiço, elefante de madeira, tapete com fibras, dois quadros, mesa/candeeiro em cogumelo e suspenso de papel. Mobiliário integrado no Masterv18; suítev17, piscina e arquitetura preservadas.

Addon Poliigon usado para reimportar/reutilizar os materiais4K7827 e7760; chenille7442 da biblioteca já licenciada, com derivação terracota. Custo adicional0créditos. Biblioteca local externa `C:/Users/DIOGO/Poliigon/Library`, sem texturas redistribuídas no Git. Livros/arte são geometrias autorais; a fotografia não foi aplicada como textura.

QA em previews: deslocadas prateleiras que cruzavam um vão; corrigida interseção manta/edredão; retirada arte antiga; berço afastado da parede e reposto no envelope anterior (aprox7,08–7,82mX;0,98–2,36mY). Separação lateral nominal cama/berço77cm, sem certificação integral de circulação. Colchão sem peluches no berço; brinquedos decorativos fora dele.

Limites: disposição adaptada ao CAD, não réplica da arquitetura da fotografia. Móveis/brinquedos são modelos visuais e dimensões propostas, não produtos certificados nem desenhos de fabrico. Qualidade visual ainda não equivale integralmente à fotografia; renders classificados como previews, sem aprovação final. Reproduzir a partir do Masterv17 com scripts `blender_children_v18.py`, `blender_children_qa_v18.py`, `blender_children_clearance_v18.py`, `blender_render_v18.py`.
'''
for path in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/path
 if 'Quarto das crianças v18' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/CHILDREN_V18.md').write_text('# Quarto das crianças — v18\n'+note,encoding='utf-8')
(R/'history/summaries/2026-10-26-children-v18.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v18']={'master':'model/blender/Casa_Palma_Master_v18.blend','gallery':'model/visual-v18/index.html','status':'visual_study_pending_validation','poliiigon_assets':[7827,7760,7442],'bed_cot_nominal_gap_m':.77};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=O/'provenance.json';d=json.loads(p.read_text());d['reference_sha256']=hashlib.sha256(Path(d['reference']).read_bytes()).hexdigest();p.write_text(json.dumps(d,indent=2))
print('Verified',len(records),'native previews; gallery and decision history updated')
