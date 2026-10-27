from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v26';records=json.loads((O/'render-log.json').read_text());assert len(records)==3
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
note='''
## 27-10-2026 — Piscina v26: chaise baseada na fotografia do cliente

Substituído colchão v25 por uma chaise individual com base baixa de três frisos arredondados em bronze/verde-azeitona, assento espesso bege, encosto inclinado a 60 graus e almofada verde-sálvia. Modelação autoral com malhas de cantos curvos e perfis de enchimento, vivos e costuras; materiais têxteis derivados do Poliigon 7442 reutilizado pelo addon (FINISHED), sem compras. Fotografia usada como referência, não como textura.

Peça adaptada ao patamar de 1 m: largura 0,84 m, comprimento aproximado 1,785 m, altura máxima cerca de 0,91 m sobre o patamar; assento a aproximadamente 40 cm sobre o patamar. Folga lateral nominal de 8 cm de cada lado. Não são dimensões medidas do produto fotografado. A fotografia não determina material comercial exato, verso ou construção interna. Resultado é uma interpretação visual adaptada; não declarar réplica perfeita nem aprovação de produto exterior.

QA reposicionou encosto e almofada para eliminar interpenetração visível, prolongou assento para ligar ao encosto e aqueceu tecido para bege. Três previews Cycles/OptiX 1920x1080 verificadas. Modelo anterior arquivado fora das cenas; piscina 3,88 x 2,80 m, patamar posterior 60 cm e lanterna preservados. Água inalterada por hash. Limitações dimensionais e compatibilização com laje registadas na v25 permanecem.

Master v26 independente; scripts blender_pool_v26.py, blender_pool_qa_v26.py e blender_render_v26.py. Referência externa: E:/OneDrive/GD1/Casa Alvalade/Fotos piscina/cadeirao sofa piscina.jpeg, SHA256 em verification.json. Não adicionada fotografia a assets.
'''
for rel in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/rel;p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n'+note,encoding='utf-8')
(R/'docs/POOL_V26.md').write_text('# Chaise piscina v26\n'+note,encoding='utf-8');(R/'history/summaries/2026-10-27-pool-v26.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v26']={'master':'model/blender/Casa_Palma_Master_v26.blend','gallery':'model/visual-v26/index.html','status':'reference_interpretation_pending_validation','pool_envelope_m':[3.88,2.8],'chaise_nominal_m':[.84,1.785,.91],'poliigon_asset':7442};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
labels={'chaise-detail':'Chaise — assento, encosto e almofada','chaise-side':'Perfil e base com três frisos','pool-overview':'Integração na piscina'}
base=(R/'model/visual-v25/index.html').read_text(encoding='utf-8').split('<main>')[0].replace('v25','v26').replace('V25','V26').replace('Mais patamar, lounge mais baixo','Uma nova chaise junto à água').replace('Conjunto 3,88 × 2,80 m. Patamar traseiro de 60 cm; água preservada. Colchão sem pernas e lanterna junto às almofadas.','Base baixa com três frisos, assento bege espesso, encosto inclinado e almofada verde-sálvia. Modelação adaptada à fotografia e ao patamar.')
html=base+'<main>'
for r in records:html+=f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}"></a><figcaption>{labels[r["id"]]} — PREVIEW Cycles 1920 × 1080</figcaption></figure>'
(O/'index.html').write_text(html+'<p>Interpretação da fotografia, adaptada a 84 cm de largura. Materiais Poliigon; não é réplica dimensional certificada nem render final aprovado.</p></main></html>',encoding='utf-8');print('v26 verified and documented')
