from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v22'
records=json.loads((O/'render-log.json').read_text());assert len(records)==6
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
labels={'terrace-new':'Terraço — conjunto','sunlounger':'Espreguiçadeira e pedra','shelf-lantern':'Prateleira e lanterna','planter-continuity':'Continuidade do canteiro','terrace-new-evening':'Terraço ao fim da tarde','shelf-lantern-evening':'Iluminação e vidro'}
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{labels[r["id"]]} · Cycles / OptiX · 1920 × 1080 · PREVIEW</figcaption></figure>' for r in records)
base=(R/'model/visual-v21/index.html').read_text(encoding='utf-8');head=base.split('<main>')[0].replace('Terraço v21','Terraço v22').replace('TERRAÇO / V21','TERRAÇO / V22').replace('Viver ao ar livre','Pedra, sombra e vegetação').replace('Bancada exterior na parede do WC social e lounge em L à esquerda da entrada. Piscina preservada.','Bloco e canteiro prolongados junto ao vidro, pavimento de pedra, espreguiçadeira, chapéu de sol e lanternas.').replace('Master_v21','Master_v22').replace('TERRACE_V21','TERRACE_V22')
(O/'index.html').write_text(head+'<main>'+cards+'<p class="note">Estudo visual baseado na fotografia. Produto exato da pedra, solução de plantação, fixação do chapéu e compatibilidade com o equipamento barbecue por confirmar. A cuba original da piscina mantém-se inalterada. Não são renders finais aprovados.</p></main></html>',encoding='utf-8')
note='''
## 26-10-2026 — Terraço v22: continuidade, pedra e sombra

Masterv22 derivado do v21. Prolongado o bloco junto ao vidro, deY−5,33381 até−2,54m, X1,60319–1,84319m, com topo4,03m e terra3,982m, em continuidade com a piscina. Retirados os três vasos soltos dessa faixa e substituídos por canteiro contínuo e vegetação. A cuba original e338objetos da coleção da piscina não foram alterados; comparação por hash em verification.json. O canal superficial reproduz a intenção visual; não define profundidade radicular ou solução construtiva.

Pavimento integral do terraço em placas de aparência limestone bege-acinzentada, modulação proposta60cm e juntas3mm. Material mineral procedural autoral; fotografia não usada como textura. Produto exato e acabamento físico não identificáveis na imagem. Camada de estudo reversível sobre a laje, sem declarar cotas construtivas validadas.

Espreguiçadeira1,90×0,72m, estrutura em madeira, ripas, colchão, encosto a28graus e almofada. Implantada paralela à frente da piscina; cerca1,20m entre ela e a bancada. Chapéu de sol de2,50m de diâmetro no intervalo, com painéis de tela, varetas, escoras, haste e base. A base ocupa parte do intervalo; passagem pelo lado da entrada. Dimensionamento de base/fixação, vento e compatibilidade térmica com barbecue por validar, não prescritos para execução.

Prateleira reformulada com pedra, remate bronze, painel ripado, iluminação inferior e três pequenos vasos. Duas lanternas com estrutura metálica, quatro painéis de vidro, vela, chama e luz própria: uma no pavimento junto à espreguiçadeira e outra na bancada. QA corrigiu normais dos vidros e adensou/variou a vegetação.

Addon Poliigon utilizado para reutilizar7760(carvalho) e7442(chenille); materiais existentes para os restantes elementos. Sem aquisição paga e sem redistribuição de mapas. Modelação é geometria Blender/Python autoral, não geração automática de objetos pelo addon.

Seis previews Cycles/OptiX1920×1080,64samples, incluindo duas cenas de iluminação de fim de tarde. Qualidade ainda não equivale perfeitamente à fotografia; cores, vegetação e detalhes permanecem em desenvolvimento. Scripts: blender_terrace_v22.py → blender_terrace_qa_v22.py → blender_terrace_evening_v22.py → blender_render_v22.py. Originais e masters anteriores preservados.
'''
for path in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/path
 if 'Terraço v22: continuidade' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/TERRACE_V22.md').write_text('# Terraço — v22\n'+note,encoding='utf-8');(R/'history/summaries/2026-10-26-terrace-v22.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v22']={'master':'model/blender/Casa_Palma_Master_v22.blend','gallery':'model/visual-v22/index.html','status':'visual_study_pending_validation','pool_original_unchanged':True,'continuous_planter':True,'sunlounger_m':[1.9,.72],'umbrella_diameter_m':2.5,'floor':'greige limestone visual proposal, exact product unknown'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=Path('E:/OneDrive/GD1/Casa Alvalade/Fotos modelo/terraço espreguiçadeiras.png');(O/'provenance.json').write_text(json.dumps({'reference':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'use':'visual reference; not texture'},ensure_ascii=False,indent=2),encoding='utf-8')
print('Six verified previews; v22 documented')
