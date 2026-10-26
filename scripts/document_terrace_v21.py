from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v21'
records=json.loads((O/'render-log.json').read_text());assert len(records)==6
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{r["id"]} · Cycles / OptiX · 1920 × 1080 · PREVIEW</figcaption></figure>' for r in records)
base=(R/'model/visual-v20/index.html').read_text(encoding='utf-8');head=base.split('<main>')[0].replace('Escritório e correções v20','Terraço v21').replace('PISO 1 / V20','TERRAÇO / V21').replace('Um lugar para trabalhar','Viver ao ar livre').replace('Escritório em carvalho, aparadores reduzidos e parcialmente embutidos, teto branco e pavimento de cozinha em pedra.','Bancada exterior na parede do WC social e lounge em L à esquerda da entrada. Piscina preservada.').replace('Master_v20','Master_v21').replace('OFFICE_V20','TERRACE_V21')
(O/'index.html').write_text(head+'<main>'+cards+'<p class="note">Mesa alta omitida: a faixa de2,15m entre bancada e piscina não acomoda trabalho, mesa, bancos ocupados e passagem. Equipamentos e instalação são propostas visuais; especificações técnicas por confirmar. Qualidade ainda em desenvolvimento.</p></main></html>',encoding='utf-8')
note='''
## 26-10-2026 — Terraço v21

Novo Masterv21 derivado do v20. Bancada exterior de2,34×0,64m na face exterior da parede do WC social: lavalouças escavado com cuba metálica e torneira, barbecue com tampa curva, pega, termómetro e quatro comandos, frigorífico com porta de vidro, interior e garrafas, frentes ripadas, prateleira e iluminação linear. Equipamentos genéricos modelados, não produtos comerciais homologados ou desenhos de instalação.

Banco em L no lado esquerdo ao sair para o terraço (sentido−Y, lado+X), com estofos, almofadas, iluminação inferior, mesa baixa, taça e velas. Vasos, ramagens e projetores junto às plantas. Materiais Poliigon7760 e7442 reutilizados pelo addon com seleção limpa; sem compras nem redistribuição dos mapas. Madeiras/tecidos representam aparência, não especificações de durabilidade exterior.

Mesa alta: não implantada. Distância bancada/piscina aproximadamente2,15381m; uma faixa de trabalho1,00m + mesa0,50m + bancos ocupados0,60m já ocupa2,10m, sem passagem independente. O banco e a mesa baixa são a proposta nesta versão. Circulação global ainda não certificada.

Preservação da piscina: hashes antes/depois de338objetos (nomes, matrizes, vértices de malhas e atribuições de materiais) idênticos em verification.json. Nenhum objeto da coleçãoV10_POOL_CLIENT_LAYOUT alterado. Móveis antigos sobrepostos à bancada e lounge arquivados numa coleção sem ligação à cena. Modelos anteriores preservados.

Seis previews Blender Cycles/OptiX1920×1080,64samples; quatro vistas diurnas e duas de iluminação de fim de tarde. Cena de iluminação independente com geometria ligada; fontes solares copiadas, sem alterar as fontes originais. Verificadas imagens e hashes. Não declarar equivalência perfeita às fotografias: vegetação, materiais e equipamento precisam refinamento. Instalações de água/esgoto/energia, ventilação, afastamentos térmicos e fixações por compatibilizar com equipamento selecionado e projeto técnico.

Scripts: blender_terrace_v21.py → blender_terrace_qa_v21.py → blender_terrace_evening_v21.py → blender_render_v21.py. BibliotecaPoliigon local externa preservada.
'''
for path in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/path
 if 'Terraço v21' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/TERRACE_V21.md').write_text('# Terraço — v21\n'+note,encoding='utf-8');(R/'history/summaries/2026-10-26-terrace-v21.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v21']={'master':'model/blender/Casa_Palma_Master_v21.blend','gallery':'model/visual-v21/index.html','status':'visual_study_pending_validation','pool_unchanged':True,'high_table':'omitted; insufficient working and circulation clearance','counter_to_pool_m':2.15381};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
refs=[Path('E:/OneDrive/GD1/Casa Alvalade/Fotos modelo')/n for n in ['terraço banco em L .png','terraço barbecue 1.png','terraço barbecue.png']];(O/'provenance.json').write_text(json.dumps([{'reference':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'use':'visual reference, not texture'} for p in refs],ensure_ascii=False,indent=2),encoding='utf-8')
print('Six preview files verified; gallery and history ready')
