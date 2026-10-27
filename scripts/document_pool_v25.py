from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v25'
records=json.loads((O/'render-log.json').read_text());assert len(records)==3
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
note='''
## 27-10-2026 — Piscina v25: profundidade 2,80 m e lounge baixo

Correção explícita do cliente: profundidade do bloco de 2,60 para 2,80 m. Acrescentados 20 cm apenas atrás da água, aumentando patamar posterior de 0,40 para 0,60 m. Canteiro posterior e parede deslocados 20 cm para trás; blocos laterais prolongados. Largura 3,88 m mantida. Água livre 2,24 x 1,84 m e respetiva geometria integral inalteradas por hash. A discrepância anterior relativamente a água pedida 2,40 x 2,00 m permanece.

Novo limite traseiro Y−8,13381; laje anterior termina em Y−7,93381. Correção do cliente registada, mas compatibilidade da laje e CAD pendente. Não foi ampliada silenciosamente a laje estrutural. Profundidade 2,80 m exclui parede posterior de 10 cm. Altura do topo mantém 0,87 m sobre pavimento-base.

Retirada a espreguiçadeira alta integrada na piscina, arquivada fora das cenas. Novo colchão 0,76 x 1,66 x 0,14 m diretamente no patamar, sem pernas nem estrutura de madeira; almofadão 0,70 x 0,42 x 0,23 m na cabeceira, costuras de contorno e pegas têxteis. Materiais chenille cream e taupe derivados do Poliigon 7442, reutilizado pelo addon com FINISHED; sem compra. UV com escala física de trabalho 0,25 m. Aparência proposta, não produto exterior certificado.

Lanterna de vidro com vela, pavio, chama, pega e luz própria colocada no extremo esquerdo do patamar posterior quando visto de frente, junto às almofadas. Base 18 x 18 cm; caixa com 29 cm de altura. Mantidas as lanternas do muro e restante terraço.

Master v25 independente e três previews Cycles/OptiX 1920 x 1080, 64 samples. Nenhum render declarado final. Scripts blender_pool_v25.py e blender_render_v25.py; verification.json com objetos alterados e verificação da água.
'''
for rel in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/rel;p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n'+note,encoding='utf-8')
(R/'docs/POOL_V25.md').write_text('# Piscina v25\n'+note,encoding='utf-8');(R/'history/summaries/2026-10-27-pool-v25.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v25']={'master':'model/blender/Casa_Palma_Master_v25.blend','gallery':'model/visual-v25/index.html','status':'client_dimension_correction_site_compatibility_pending','pool_envelope_m':[3.88,2.8],'rear_platform_depth_m':.6,'water_unchanged':True,'mattress_m':[.76,1.66,.14],'slab_compatibility':'new rear boundary 20cm beyond prior slab model; not validated'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
labels={'pool-overview':'Conjunto 3,88 × 2,80 m · patamar traseiro 60 cm','low-lounge':'Colchão baixo, sem pernas, e almofadão','rear-platform':'Patamar ampliado e lanterna à esquerda'}
html='''<!doctype html><html lang="pt"><meta charset="utf-8"><title>Casa Palma — Piscina v25</title><style>body{margin:0;background:#eee9df;color:#243738;font:18px Georgia}header,main{max-width:1280px;margin:auto;padding:35px}h1{font-size:48px}img{width:100%;display:block}figure{margin:30px 0;background:white}figcaption{padding:18px}a{color:#496c64}p{line-height:1.6}</style><header><p>CASA PALMA / V25</p><h1>Mais patamar, lounge mais baixo</h1><p>Conjunto 3,88 × 2,80 m. Patamar traseiro de 60 cm; água preservada. Colchão sem pernas e lanterna junto às almofadas.</p><a href="../blender/Casa_Palma_Master_v25.blend">Master Blender v25</a> · <a href="../../docs/POOL_V25.md">Decisões e medidas</a></header><main>'''
for r in records:html+=f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}"></a><figcaption>{labels[r["id"]]} — PREVIEW Cycles 1920 × 1080</figcaption></figure>'
html+='<p>Correção dimensional do cliente. A extensão traseira ultrapassa em 20 cm a laje anterior representada; compatibilização técnica pendente. Água livre mantém 2,24 × 1,84 m.</p></main></html>'
(O/'index.html').write_text(html,encoding='utf-8');print('v25 gallery and verified previews documented')
