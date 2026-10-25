"""Archive evidence and produce the local v09 review page."""
from pathlib import Path
import json,hashlib,shutil
from PIL import Image,ImageOps,ImageDraw
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v09'
src=Path('E:/OneDrive/GD1/Casa Alvalade/Fotos piscina/WhatsApp Image 2026-09-25 at 17.15.26.jpeg')
dst=R/'assets/pool/reference/piscina_existente_20260925.jpeg'
if not dst.exists():shutil.copy2(src,dst)
mfile=R/'assets/MANIFEST.json';m=json.loads(mfile.read_text(encoding='utf-8'));rel=dst.relative_to(R).as_posix()
if not any(f['path']==rel for f in m['files']):m['files'].append(dict(path=rel,source_filename=src.name,bytes=dst.stat().st_size,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),origin='Client attachment 2026-10-25; actual existing pool',classification='assets/pool/reference'))
m['total_files']=len(m['files']);m['total_bytes']=sum(f['bytes'] for f in m['files']);m['generated_at']='2026-10-25';mfile.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
g=json.loads((O/'geometry.json').read_text());p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v09']={'master':'model/blender/Casa_Palma_Master_v09.blend','gallery':'model/visual-v09/index.html','status':'pending_validation','client_layout':g,'supersedes':'v08 pool dimensions and opposite-facade window height'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
note='''
## 25-10-2026 — v09: piscina e janelas revistas pelo cliente

- Zonas transversais: 0,24 + 2,40 + 1,00 + 0,24 = 3,88m. A faixa lateral inclui os 0,60m originais mais 0,40m novos, à direita na vista frontal.
- Profundidade: 0,20m plantas + 0,40m faixa posterior + 2,00m piscina = 2,60m.
- Estas são zonas nominais. A condição exterior3×2m / água2,4×2m / faixa0,6m não comporta paredes de espessura positiva. Modelo usa paredes provisórias de8cm dentro das zonas: água livre2,24×1,84m. Não declarar2,4×2m líquidos validados; requer desenho de fabrico.
- Alturas dos bancos, espessuras, vidro, fixações e drenagem são propostas visuais reversíveis, sem dimensionamento estrutural. A faixa posterior de40cm não é uma espreguiçadeira de profundidade integral.
- Cinco janelas opostas ao terraço: topo1,95m mantido; altura0,60m; peitoril1,35m; largurasCAD mantidas. Substitui a altura1,60m da v08.
- Masterv08 preservado; novo Masterv09 e cena isolada de revisão. Fotografia real arquivada com SHA256. Previews Cycles efetivamente executadas; não são renders finais aprovados.
'''
for name in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/name
 if 'v09: piscina e janelas revistas' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/POOL_V09.md').write_text('# Piscina v09 — revisão dimensional\n'+note+'\nReprodução: executar blender_pool_v09.py sobre Masterv08; depois blender_pool_v09_review.py e blender_render_v09.py. Originais anteriores preservados. A cena CP_V09_POOL_REVIEW usa chão neutro apenas para inspeção, não altera o CAD.\n',encoding='utf-8')
(R/'history/summaries/2026-10-25-pool-v09.md').write_text(note,encoding='utf-8')
cards=''
for id,title in [('pool-front','Conjunto frontal'),('pool-top','Planta superior'),('pool-detail','Painel e acesso lateral'),('kitchen-a','Janelas com 60 cm')]:
 cards+=f'<figure><a href="previews/{id}.jpg"><img src="previews/{id}.jpg"></a><figcaption>{title} · preview Cycles 1920 × 1080</figcaption></figure>'
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma · Piscina v09</title><style>body{background:#eee9df;color:#203b32;font:17px system-ui;margin:0}main{max-width:1400px;margin:auto;padding:40px}h1{font:48px Georgia}img{width:100%;display:block}figure{margin:36px 0}figcaption{padding:14px;background:#fff}a{color:inherit}p{max-width:1000px;line-height:1.6}.note{background:#fff;padding:24px}</style><main><small>CASA PALMA / REVISÃO 09</small><h1>Piscina, banco e jardim</h1><p>3,88 × 2,60 m · banco lateral de 1 m · plantas laterais de 24 cm · faixa posterior de 40 cm + plantas de 20 cm.</p><p class="note">Estudo dimensional, não projeto de execução. Zona nominal de água: 2,40 × 2 m. Com paredes provisórias de 8 cm, água livre modelada: 2,24 × 1,84 m. Esta diferença exige compatibilização com o desenho de fabrico. Alturas dos bancos e soluções construtivas permanecem provisórias.</p><nav><a href="../blender/Casa_Palma_Pool_v09.blend">Piscina Blender autónoma</a> · <a href="../blender/Casa_Palma_Master_v09.blend">Master Blender v09</a> · <a href="../visual-v08/index.html">Casa completa v08 (anterior)</a> · <a href="../../docs/POOL_V09.md">Relatório</a> · <a href="geometry.json">Dimensões</a></nav>'''+cards+'''<h2>Referências fornecidas</h2><figure><img src="../../assets/pool/reference/piscina_existente_20260925.jpeg"><figcaption>Piscina existente — fotografia fornecida pelo cliente</figcaption></figure><figure><img src="../../assets/pool/reference/projecto piscina.png"><figcaption>Intenção visual — não constitui levantamento dimensional</figcaption></figure><p>A galeria v08 mantém as imagens anteriores. Esta revisão apresenta apenas as zonas alteradas; as restantes divisões não foram novamente renderizadas.</p></main></html>''',encoding='utf-8')
print('v09 documentation and evidence archived')
