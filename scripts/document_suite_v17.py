"""Publish only verifiable native renders; retain explicit visual/circulation limits."""
from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v17'
records=json.loads((O/'render-log.json').read_text())
records=[r for r in records if r['id'] in ('suite-wide','suite-furniture','suite-detail')]
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{r["id"]} · {r["resolution"][0]} × {r["resolution"][1]} · {r["status"]}</figcaption></figure>' for r in records)
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma — Suíte v17</title><style>body{margin:0;background:#eee9df;color:#352f26;font:17px/1.65 Georgia,serif}header,section{max-width:1300px;margin:auto;padding:40px}h1{font-size:clamp(38px,5vw,76px);font-weight:400;margin:12px 0}small{letter-spacing:.22em}a{color:inherit}figure{margin:35px 0}img{width:100%;display:block}figcaption{font:13px/2 system-ui;color:#766650}nav{display:flex;gap:25px;flex-wrap:wrap}.note{border-top:1px solid #b9ad99;padding-top:22px}</style><header><small>CASA PALMA / PRIVATE RESIDENCE</small><h1>Suíte em bouclé e carvalho</h1><p>V17 · Mobiliário modelado no duplex real a partir da referência do cliente.</p><nav><a href="../blender/Casa_Palma_Master_v17.blend">Master Blender</a><a href="../visual-v15/index.html">Antes · v15</a><a href="../../docs/SUITE_V17.md">Materiais e limitações</a></nav></header><section>'''+cards+'''<div class="note">Imagens renderizadas no Blender Cycles/OptiX. Estudos para revisão, não finais aprovados. A arquitetura real difere da fotografia; mantiveram-se CAD, vãos e roupeiro. Passagem nominal de 56 cm entre banco e cómoda: compatibilização de circulação pendente. Texturas Poliigon licenciadas permanecem na biblioteca local e não são redistribuídas.</div></section></html>''',encoding='utf-8')
note='''
## 26-10-2026 — Suíte v17 / referência do cliente

Cama com cabeceira bouclé, banco com pés de carvalho, cómoda de seis gavetas, cadeirão curvo, duas mesas de cabeceira, tapete com malha de fibras e quadro em relevo modelados e integrados no Masterv17. Roupa de cama, manta/franjas e candeeiros revistos. Preservados arquitetura, roupeiro, piscina e janelas v16.

Poliigon usado efetivamente: aquisição gratuita e download pelo addon dos assets7827 (bouclé),7760 (carvalho) e7442 (chenille), importados pelo operador `poliigon_material`, resolução4K. Custo0créditos. Biblioteca externa `C:/Users/DIOGO/Poliigon/Library`; texturas não incluídas no Git. Guardar essa biblioteca para reutilizar o projeto. Não foram usados pixels da fotografia como texturas.

As dimensões das peças são propostas de implantação. A referência tem arquitetura diferente; não foram inventados os dois vãos altos da imagem. Folga nominal banco/cómoda56cm: layout compacto ainda não aprovado em circulação. Modelos e renders são interpretações visuais; não declarar equivalência perfeita à fotografia, execução certificada ou renders finais aprovados. Fontes, envelopes e hashes em `model/visual-v17/`.
'''
for path in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/path
 if 'Suíte v17 / referência do cliente' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/SUITE_V17.md').write_text('# Suíte principal — v17\n'+note+'\nReprodução: importar pelo addon Poliigon os três materiais indicados; abrir Masterv16, executar `blender_suite_v17.py`, `blender_suite_refine_v17.py`, `blender_suite_qa_v17.py` e renderizadorv17. Dimensões e UVs são propostas editáveis.\n',encoding='utf-8')
(R/'history/summaries/2026-10-26-suite-v17.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';data=json.loads(p.read_text(encoding='utf-8'));data['visual_revision_v17']={'master':'model/blender/Casa_Palma_Master_v17.blend','gallery':'model/visual-v17/index.html','status':'visual_study_pending_validation','poliiigon_assets':[7827,7760,7442],'circulation_pinch_m':.56};p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=O/'materials.json';data=json.loads(p.read_text());data['poliiigon_assets']=[a for a in data['poliiigon_assets'] if a['id']!=7442];data['poliiigon_assets'].append({'id':7442,'material':'FabricPlainGreyChenille019_4K','resolution':'4K','cost_credits':0});ref=Path(data['reference']);data['reference_sha256']=hashlib.sha256(ref.read_bytes()).hexdigest();p.write_text(json.dumps(data,indent=2))
print('Gallery and documentation verified:',len(records),'native images')

