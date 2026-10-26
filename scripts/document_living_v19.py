from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v19'
records=json.loads((O/'render-log.json').read_text());assert len(records)==5
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
labels={'living-kitchen':'Sala e cozinha','living':'Sala — tecidos e mobiliário','kitchen':'Cozinha — armários superiores','dining':'Zona de jantar','decor':'Detalhes de decoração'}
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{labels[r["id"]]} · 1920 × 1080 · Cycles / OptiX · PREVIEW</figcaption></figure>' for r in records)
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma — Sala e cozinha v19</title><style>body{margin:0;background:#eee7dc;color:#49392c;font:18px/1.65 Georgia,serif}header,main{max-width:1400px;margin:auto;padding:38px}h1{font-size:clamp(38px,5vw,76px);font-weight:400;line-height:1.1}small{letter-spacing:.2em}nav{display:flex;gap:24px;flex-wrap:wrap}a{color:inherit}figure{margin:36px 0}img{display:block;width:100%}figcaption{font:13px/2 system-ui;color:#76614d}.note{border-top:1px solid #baaa95;padding-top:24px}</style><header><small>CASA PALMA / PISO 1 / V19</small><h1>Carvalho, bouclé e luz</h1><p>Sala e jantar remodelados, decoração tridimensional e cinco módulos superiores na cozinha.</p><nav><a href="../blender/Casa_Palma_Master_v19.blend">Master Blender</a><a href="../visual-v15/index.html">Versão anterior do mobiliário</a><a href="../visual-v17/index.html">Suíte</a><a href="../visual-v18/index.html">Quarto das crianças</a><a href="../visual-v14/index.html">Terraço</a><a href="../../docs/LIVING_KITCHEN_V19.md">Verificação e limitações</a></nav></header><main>'''+cards+'''<p class="note">Previews produzidas no Blender. A arquitetura CAD, a ilha existente e os acabamentos do construtor prevalecem sobre as fotografias. A circulação entre jantar e ilha continua por validar. A qualidade ainda não equivale integralmente às referências. Materiais Poliigon externos, sem redistribuição de texturas.</p></main></html>''',encoding='utf-8')
note='''
## 26-10-2026 — Sala e cozinha v19

Master v19 derivado do v18, preservando quartos, piscina e arquitetura. Criados sofá modular com chaise, almofadas e manta, mesa oval e mesa lateral canelada, tapete com fios geométricos, dois aparadores, mesa e seis cadeiras de jantar, cadeira de apoio, candeeiros de mesa e suspensos, cortinados, vasos, ramagens, livros, taças, fruteira e quadro em relevo. Cinco armários superiores com painéis, portas e prateleiras, luz inferior e frentes lacadas compatíveis com a especificação existente.

Poliigon efetivamente utilizado/reutilizado pelo addon: bouclé7827, carvalho7760 e chenille7442, mapas4K locais externos. As fotografias não foram usadas como texturas. Nenhuma compra adicional ou redistribuição de biblioteca no Git.

Armários: envelope X1,73–2,104;Y0,20–2,795;Z4,35–5,07m. Folga62cm acima da bancada; vértices testados contra a cobertura modelada com margem mínima2,5cm. São dimensões propostas, não desenhos de fabrico. Ilha compacta mantida; não foi adotada a grande ilha com quatro bancos das fotografias. Mantidos os acabamentos lacados e pedra tipo Neolith do construtor, em vez de substituir a cozinha por carvalho.

QA: arquivadas peças herdadas que atravessavam o novo sofá; mesa de centro afastada da chaise; cadeira lateral deslocada; retirada peça antiga que atravessava a taça de jantar; manta suavizada; quadro removido do envidraçado e montado na parede CAD P1_W08, identificada por raycast. Cinco previews Cycles/OptiX1920×1080,64samples, revistas visualmente, com hashes no render-log.

Pendências: circulação jantar/ilha muito compacta (folga nominal aproximada13cm atrás da cadeira recolhida), não validada para uso; vegetação e tecidos ainda precisam refinamento para atingir a referência. Fotografias têm vãos altos e teto diferentes do CAD. Não declarar réplica perfeita, render final, execução aprovada ou fotorealismo equivalente. Armários e mobiliário são propostas visuais reversíveis.

Reprodução: abrir Masterv18, executar scripts/blender_living_v19.py, scripts/blender_living_qa_v19.py e scripts/blender_render_v19.py. Biblioteca Poliigon em C:/Users/DIOGO/Poliigon/Library deve acompanhar a instalação local. Originais anteriores preservados.
'''
for path in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/path
 if 'Sala e cozinha v19' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/LIVING_KITCHEN_V19.md').write_text('# Sala e cozinha — v19\n'+note,encoding='utf-8')
(R/'history/summaries/2026-10-26-living-v19.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v19']={'master':'model/blender/Casa_Palma_Master_v19.blend','gallery':'model/visual-v19/index.html','status':'visual_study_pending_validation','upper_cabinets':5,'circulation':'dining/island unresolved','poliiigon_assets':[7827,7760,7442]};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
refs=[Path('E:/OneDrive/GD1/Casa Alvalade/Fotos modelo')/n for n in ['sala e cozinha.png','sala e cozinha 1.png']]
(O/'provenance.json').write_text(json.dumps([{'reference':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'use':'visual reference only; not texture'} for p in refs],ensure_ascii=False,indent=2),encoding='utf-8')
print('Verified five previews; documented v19')
