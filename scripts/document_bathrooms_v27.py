from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v27'
records=json.loads((O/'render-log.json').read_text());assert len(records)==6
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
note='''
## 27-10-2026 — WCs v27: primeira adaptação das referências wc1/wc2

Master v27 derivado de v26, com três WCs e duas câmaras por WC. Addon Poliigon reutilizou material 7442 (FINISHED), sem compras; têxteis com UV. Fotografias externas usadas apenas como referência, não como textura. 798 objetos iniciais de detalhe e 28 objetos na correção visual; número não equivale a completude arquitetónica.

Espelhos de plano único com aro metálico e luz quente, cubas rebaixadas modeladas em pedra sinterizada, acessórios de higiene, vasos e folhas curvas, cestos com entrelaçado geométrico, toalhas pregueadas/dobradas, tapetes, prateleiras e ferragens de duche, ralos lineares, iluminação e pequeno quadro infantil. Vidros parciais antigos retirados após preview; novos painéis walk-in com 8 mm provisórios. Não foram introduzidas banheiras. Sanitas remodeladas com corpos cerâmicos arredondados, tampas e dobradiças; torneiras e corpos dos móveis conservados, com recorte para as cubas. Banco infantil acrescentado. Não são modelos comerciais exatos.

Mantidas posições e dimensões do modelo, lacado hidrófugo e cromados do construtor. Não substituídos por carvalho e bronze das referências. Pedra sinterizada recebeu uma variante visual areia, explicitamente provisória, sem identificação de produto/amostra validada. Fotografias não determinam geometria CAD nem autorizam alterações das paredes. Os WCs reais são menores que as referências: não reproduzem a mesma disposição fotográfica, janelas ou móveis largos.

Seis previews Cycles/OptiX 1920x1080 com ficheiros, resolução e SHA256 verificados. Não são renders finais aprovados nem réplica perfeita. Permanecem: correspondência com amostras reais, modelos comerciais das louças, validação dos acessos aos duches/circulação, compatibilidade técnica de cubas integradas e revisão arquitetónica completa. WCs não declarados concluídos para execução.
'''
for rel in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/rel;p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n'+note,encoding='utf-8')
(R/'docs/BATHROOMS_V27.md').write_text('# WCs — v27\n'+note,encoding='utf-8')
(R/'history/summaries/2026-10-27-bathrooms-v27.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v27']={'master':'model/blender/Casa_Palma_Master_v27.blend','gallery':'model/visual-v27/index.html','status':'preview_reference_adaptation_pending_validation','rooms':3,'cameras':6,'builder_finish_categories_retained':True,'stone_colour':'working_assumption','poliigon_asset':7442};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
html='''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Casa Palma · WCs v27</title><style>body{margin:0;background:#eee9df;color:#332c25;font:17px Georgia}header,main{max-width:1250px;margin:auto;padding:35px}h1{font-size:54px;font-weight:400}nav a{margin-right:24px;color:inherit}figure{margin:35px 0;background:#fff}img{width:100%;display:block}figcaption{padding:20px;font:14px system-ui}p{max-width:850px;line-height:1.6}.tag{font:12px system-ui;letter-spacing:2px}a{color:inherit}</style><header><p class="tag">CASA PALMA / V27 / ESTUDO DE INTERIORES</p><h1>Os três WCs</h1><p>Pedra clara, luz quente e detalhes tácteis. Adaptação às dimensões existentes, com duches e acabamentos do construtor. Previews de estudo: não constituem aprovação de execução.</p><nav><a href="#master">Principal</a><a href="#child">Crianças</a><a href="#social">Social</a><a href="../blender/Casa_Palma_Master_v27.blend">Master Blender</a><a href="../../docs/BATHROOMS_V27.md">Limitações</a><a href="../visual-v26/index.html">Versão anterior</a></nav></header><main>'''
for key,label in [('master','WC principal'),('child','WC das crianças'),('social','WC social')]:
 html+=f'<section id="{key}"><h2>{label}</h2>'
 for r in records:
  if 'wc-'+key+'-' in r['id']:html+=f'<figure><a href="previews/{r["id"]}.jpg"><img loading="lazy" src="previews/{r["id"]}.jpg" alt="{label} — {r["id"]}"></a><figcaption>PREVIEW · Cycles / OptiX · 1920 × 1080 · {r["id"]}</figcaption></figure>'
 html+='</section>'
html+='<p>Lacados e cromados preservados. Tonalidade areia da pedra é proposta visual por confirmar. Louças genéricas modeladas; mobiliário e implantação não são cópias dimensionais das fotografias.</p></main></html>'
(O/'index.html').write_text(html,encoding='utf-8');print('Six previews verified; gallery and documentation written.')

