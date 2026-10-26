from pathlib import Path
import json,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v20'
records=json.loads((O/'render-log.json').read_text());assert len(records)==5
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
labels={'office-wide':'Escritório','office-detail':'Secretária e cadeira','office-decor':'Aparador e decoração','living-corrected':'Sala — aparadores e teto corrigidos','kitchen-stone':'Pavimento da cozinha'}
cards=''.join(f'<figure><a href="../../{r["file"]}"><img src="../../{r["file"]}" loading="lazy"></a><figcaption>{labels[r["id"]]} · Cycles / OptiX · 1920 × 1080 · PREVIEW</figcaption></figure>' for r in records)
base=(R/'model/visual-v19/index.html').read_text(encoding='utf-8');head=base.split('<main>')[0].replace('Sala e cozinha v19','Escritório e correções v20').replace('V19','V20').replace('Carvalho, bouclé e luz','Um lugar para trabalhar').replace('Sala e jantar remodelados, decoração tridimensional e cinco módulos superiores na cozinha.','Escritório em carvalho, aparadores reduzidos e parcialmente embutidos, teto branco e pavimento de cozinha em pedra.').replace('Master_v19','Master_v20').replace('LIVING_KITCHEN_V19','OFFICE_V20')
(O/'index.html').write_text(head+'<main>'+cards+'<p class="note">Modelação integrada no duplex real. Nichos de parede e mobiliário são propostas visuais reversíveis. Não são desenhos de fabrico ou validação estrutural. Previews, ainda sem equivalência fotográfica final.</p></main></html>',encoding='utf-8')
note='''
## 26-10-2026 — Escritório e correções P1 v20

Pedido do cliente: aparadores sob janelas com metade da largura, aproximadamente50% da profundidade embutida; pavimento de pedra a partir da ilha cobrindo cozinha; teto integralmente branco; escritório inspirado em escritorio.png.

Executado no Masterv20, preservando v19: dois aparadores reduzidos de1,50 para0,75m, deslocados27,5cm em direção à parede, com cerca25cm para dentro da face interior. Cavidades Boolean reversíveis e saliências exteriores modeladas. A parede existente tem15cm: o pormenor do nicho/saliência é uma proposta geométrica baseada na indicação do cliente, não levantamento CAD nem solução estrutural validada. Não declarar obra aprovada.

Pedra da cozinha: campo desdeX1,709 atéX4,10m (face da ilha voltada para sala),Y−0,498 até3,8156m. Material existente tipoNeolith, limite exato interpretado a partir da indicação; junta/construção a confirmar. Duas águas do teto com material branco dedicado; corrigida atribuição indevida de carvalho numa água da v19.

Escritório: secretária1,20×0,55m com pés em painel, cadeira giratória estofada com base de cinco braços e rodas, cadeirão bouclé, aparador estreito na parede nascente, duas prateleiras iluminadas, quadro em relevo, candeeiro de mesa e suspenso linear, tapete com trama geométrica, livros, vasos, taças, canetas e ramagens. Implantação adaptada aos vãos baixos CAD e ao espaço compacto; não reproduz os vãos altos da fotografia. Estudo visual, não produto ou medidas de fabrico aprovadas.

Addon Poliigon usado com seleção limpa: reutilizados materiais7827/7760 e chenille7442 da biblioteca local. Sem compra ou redistribuição de texturas. QA corrigiu rotação das folhas e escala UV da cadeira; guarda de regressão verifica branco nas duas águas da cenaP1. Cinco previews reais Cycles/OptiX1920×1080,64samples, com hashes verificados. Ainda não declarar equivalência perfeita à fotografia ou render final; circulação global P1 e detalhe dos nichos permanecem por validar.

Reprodução: Masterv19 → scripts/blender_office_v20.py → scripts/blender_office_qa_v20.py → scripts/blender_render_v20.py. Materiais externos: C:/Users/DIOGO/Poliigon/Library.
'''
for name in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/name
 if 'Escritório e correções P1 v20' not in p.read_text(encoding='utf-8'):p.write_text(p.read_text(encoding='utf-8')+note,encoding='utf-8')
(R/'docs/OFFICE_V20.md').write_text('# Escritório e correções — v20\n'+note,encoding='utf-8');(R/'history/summaries/2026-10-26-office-v20.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v20']={'master':'model/blender/Casa_Palma_Master_v20.blend','gallery':'model/visual-v20/index.html','status':'visual_study_pending_validation','sideboard_width_m':.75,'recess_m':.25,'ceiling':'white','kitchen_stone_boundary_x':4.10,'desk_dimensions_m':[1.20,.55,.76]};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=Path('E:/OneDrive/GD1/Casa Alvalade/Fotos modelo/escritorio.png');(O/'provenance.json').write_text(json.dumps({'reference':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'use':'visual reference, not texture'},indent=2),encoding='utf-8')
print('Five previews verified; v20 gallery and history ready')
