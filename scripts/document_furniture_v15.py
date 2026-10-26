"""Portable catalogue, preview gallery, provenance and validation."""
from pathlib import Path
import json,hashlib,re,html
from PIL import Image,ImageOps,ImageDraw
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v15';cat=json.loads((O/'catalog.json').read_text());checks=json.loads((O/'verification.json').read_text())
sources=Path('E:/OneDrive/GD1/Casa Alvalade/Fotos modelo/Casa_Palma_Dossier_Referencias_Fotograficas/FOTOS');refs=[]
for name in sorted({a['reference'] for a in cat['assets']}):
 found=list(sources.rglob(name));p=found[0] if found else None
 refs.append(dict(filename=name,local_source=str(p) if p else None,sha256=hashlib.sha256(p.read_bytes()).hexdigest() if p else None,usage='client-provided visual reference only; not used as texture; no photo redistributed',dimensions='not established by photograph'))
(O/'references.json').write_text(json.dumps(refs,ensure_ascii=False,indent=2),encoding='utf-8')
note='''
## 26-10-2026 — v15: mobiliário das referências e janela das escadas

- Janela junto à escada identificada comoP1_V10 pelo alinhamento ao eixo da escada x10,35m; base ao piso doP1, topo1,95m e larguraCAD mantidos. Restantes quatro janelas preservadas.
- Criados e integrados16conjuntos: secretária; sofá; mesa de centro; tapete com fibras geométricas; cadeirão de madeira; dois aparadores iguais; ilha; cama/cabeceira têxtil; duas mesas de cabeceira; cama Montessori; berço; três conjuntos móvel/espelhoWC.
- Mesas Kuben e aparadores Unda interpretados a partir das fotografias, sem afirmar réplicas dimensionais. Dois aparadores sob janelas centrais, com dimensões iguais verificadas. Berço fechado no modelo, sem copiar a frente aberta da fotografia; modelo visual, não produto certificado.
- Ilha mantém implantação compacta existente e pedra sinterizada/tipoNeolith; móveisWC mantêm MDF hidrófugo lacado e tampos existentes. Referência estética não substitui materiais do construtor.
- Correções deQA: almofada antiga suspensa retirada; cama Montessori com recortes geométricos; espelhos colocados à frente do suporte; monitor antigo que atravessava o pilar retirado; tapete adensado.
- Masterv14 preservado; Masterv15 e biblioteca de mobiliário em coleções separadas. Catálogo, fontes comSHA256 e previews por divisão. Fotografias não usadas como texturas nem redistribuídas.
- Limites: dimensões de mobiliário são propostas ajustadas ao modelo, não fichas de fabricante; qualidade visual e circulação completa ainda por validar; geometrias herdadas de arquitetura mantêm pendências anteriores. Sem novos renders4K finais.
'''
for name in ('docs/STATUS.md','docs/DECISION_LOG.md'):
 p=R/name;s=p.read_text(encoding='utf-8')
 if 'v15: mobiliário das referências' not in s:p.write_text(s+note,encoding='utf-8')
(R/'docs/FURNITURE_V15.md').write_text('# Mobiliário v15\n'+note+'\nReprodução: abrir Masterv14; executar blender_furniture_v15.py, blender_refine_v15.py, blender_finish_v15.py, blender_library_complete_v15.py e blender_present_v15.py; renderizar com blender_render_v15.py em lotes curtos. Exportar biblioteca em Blender de fundo com blender_export_furniture_v15.py. As coleções CP_ASSET_* podem ser importadas com Append; mantêm coordenadas do duplex para reintegração.\n',encoding='utf-8')
(R/'history/summaries/2026-10-26-furniture-v15.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v15']={'master':'model/blender/Casa_Palma_Master_v15.blend','library':'model/blender/Casa_Palma_Furniture_Library_v15.blend','assets':len(cat['assets']),'stair_window':'P1_V10 sill0 head1.95 CAD width retained','furniture_status':'visual_proposals_not_manufacturer_dimensions','pool':'retained approved visual model'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
views=json.loads((O/'views.json').read_text());cards='';rows=''
for v in views:
 p=O/'previews'/f"{v['id']}.jpg";assert p.exists(),p
 cards+=f'<figure data-floor="{v["floor"]}"><a href="previews/{v["id"]}.jpg"><img loading="lazy" src="previews/{v["id"]}.jpg"></a><figcaption>{html.escape(v["room"])} · {v["id"]} · preview Cycles1080p</figcaption></figure>'
for a in cat['assets']:
 sz=checks['assemblies'][a['id']]['size'];rows+=f'<tr><td>{a["id"]}</td><td>{a["reference"]}</td><td>{" × ".join(f"{x:.2f}" for x in sz)} m</td></tr>'
(O/'index.html').write_text('''<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma · Mobiliário v15</title><style>body{background:#eee9df;color:#203b32;font:17px system-ui;margin:0}main{max-width:1400px;margin:auto;padding:40px}h1{font:48px Georgia}img{width:100%;display:block}figure{margin:32px 0}figcaption{padding:14px;background:white}a{color:inherit}p{max-width:1050px;line-height:1.6}td{padding:10px;border-bottom:1px solid #bbb}table{width:100%;font-size:14px}nav{display:flex;gap:22px;flex-wrap:wrap}.note{background:white;padding:22px}</style><main><small>CASA PALMA / 26 OUTUBRO 2026 / V15</small><h1>Mobiliário integrado no duplex</h1><p>16 conjuntos editáveis, baseados nas referências fornecidas. Janela das escadas prolongada até ao piso. Piscina preservada.</p><nav><a href="../blender/Casa_Palma_Master_v15.blend">Master Duplex</a><a href="../blender/Casa_Palma_Furniture_Library_v15.blend">Biblioteca Blender ·16coleções</a><a href="../../docs/FURNITURE_V15.md">Relatório</a><a href="../visual-v13/index.html">Terraço e duplex</a><a href="catalog.json">Catálogo</a></nav><p class="note">Previews de estudo. Dimensões de mobiliário propostas, não medidas extraídas das fotografias. Materiais da ilha e dos WCs respeitam as especificações existentes. Modelos autorais; não réplicas certificadas nem projeto de fabrico.</p>'''+cards+'<h2>Catálogo e envelopes do modelo</h2><table><tr><th>Conjunto</th><th>Referência</th><th>Envelope X × Y × Z</th></tr>'+rows+'</table></main></html>',encoding='utf-8')
for row in json.loads((O/'render-log.json').read_text()):
 p=R/row['file'];assert Image.open(p).size==tuple(row['resolution']);assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
for link in re.findall(r'(?:src|href)="([^"]+)"',(O/'index.html').read_text(encoding='utf-8')):assert (O/link).exists(),link
p=R/'README.md';s=p.read_text(encoding='utf-8');banner='> **Mobiliário v15:** [galeria](model/visual-v15/index.html) · [Master Duplex](model/blender/Casa_Palma_Master_v15.blend) · [biblioteca Blender](model/blender/Casa_Palma_Furniture_Library_v15.blend). 16 conjuntos interpretados das fotografias; previews e dimensões propostas.\n\n'
if '**Mobiliário v15:**' not in s:p.write_text(s.replace('# CASA PALMA\n','# CASA PALMA\n\n'+banner,1),encoding='utf-8')
print('Verified',len(views),'previews,16 assemblies, gallery links and source provenance')
