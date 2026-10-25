"""Document the verified revision without implying rear-chaise fit approval."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v10'
g=json.loads((O/'geometry.json').read_text())
note='''
## 25-10-2026 — v10: banco único, espreguiçadeira e vegetação

- Cliente pede um só degrau/banco à direita e patamar restante à altura do topo da cuba. Modelado banco a45cm do pavimento, profundidade45cm (hipóteses de ergonomia), patamar contínuo a87cm do pavimento. Sem validação de acesso/segurança.
- Retiradas almofadas soltas; espreguiçadeira lateral modelada com estrutura, ripas, pernas, articulações e colchão. Modelo autoral, sem assets de terceiros.
- Vegetação lateral mais densa, alvo20cm acima da cuba. Parede traseira2,50m acima do pavimento do terraço e vegetação alta de ocultação, conforme pedido; espessura da parede, espécies, raízes e rega por validar.
- Segunda espreguiçadeira pendente: faixa posterior40cm versus largura de mobiliário70cm. Solicitada decisão entre balanço30cm sujeito a engenharia ou aumento da plataforma para70cm com redução da piscina. Não executada sem escolha.
- Masterv09 preservado. Dimensões nominais/livres da piscina e janelas permanecem como na v09. Previews são estudos, não aprovação final.
'''
for path in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/path;s=p.read_text(encoding='utf-8')
 if 'v10: banco único' not in s:p.write_text(s+note,encoding='utf-8')
(R/'docs/POOL_V10.md').write_text('# Piscina v10\n'+note+'\nReprodução: Masterv09 → blender_pool_v10.py → blender_pool_v10_refine.py → blender_render_v10.py.\n',encoding='utf-8')
(R/'history/summaries/2026-10-25-pool-v10.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v10']={'master':'model/blender/Casa_Palma_Master_v10.blend','status':'rear_chaise_pending_client_fit_decision','geometry':g};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
cards=''.join(f'<figure><a href="previews/{id}.jpg"><img src="previews/{id}.jpg"></a><figcaption>{label} · preview Cycles</figcaption></figure>' for id,label in [('pool-front','Banco único, patamar e parede vegetal'),('pool-top','Implantação superior'),('pool-detail','Espreguiçadeira e acesso')])
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma · Piscina v10</title><style>body{background:#eee9df;color:#203b32;font:17px system-ui;margin:0}main{max-width:1400px;margin:auto;padding:40px}h1{font:48px Georgia}img{width:100%;display:block}figure{margin:36px 0}figcaption{padding:14px;background:white}a{color:inherit}p{max-width:1000px;line-height:1.6}.note{background:white;padding:24px}</style><main><small>CASA PALMA / REVISÃO 10</small><h1>Um patamar para descansar</h1><p>Banco único · patamar nivelado · espreguiçadeira lateral · vegetação alta e densa.</p><p class="note">A segunda espreguiçadeira aguarda decisão: a faixa posterior tem 40 cm; uma peça de 70 cm exige balanço sobre a água ou aumento da plataforma. Não foi reduzida artificialmente para caber. Alturas de acesso, soluções construtivas e plantação continuam propostas a validar.</p><nav><a href="../blender/Casa_Palma_Master_v10.blend">Master Blender v10</a> · <a href="../visual-v09/index.html">Comparar v09</a> · <a href="../../docs/POOL_V10.md">Relatório</a></nav>'''+cards+'''<p>As restantes divisões e janelas mantêm a revisão v09. A água livre permanece 2,24 × 1,84 m dentro da zona nominal2,40 × 2m, com paredes provisórias8cm. Cena de inspeção com chão neutro; não constitui render final aprovado.</p></main></html>''',encoding='utf-8')
print('v10 documentation generated; pending decision explicit')
