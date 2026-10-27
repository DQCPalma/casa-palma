from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v28';records=json.loads((O/'render-log.json').read_text(encoding='utf-8-sig'));assert len(records)==30
assert all(r['resolution']==[1920,1080] and r['engine']=='CYCLES' and r['device']=='OPTIX' for r in records)
note='''
## 27-10-2026 — Visita integral v28: 30 imagens Full HD

Renderização nova do Master v27, sem alteração da geometria, acabamentos ou implantação. 30 ficheiros JPEG 1920x1080, Cycles/OptiX, 64 samples com denoise; registo de execução e SHA256 em model/visual-v28/render-log.json. Seleção: hall/escadas 2; suíte 3; crianças 3; WCs 6; sala/cozinha/jantar 5; escritório 3; terraço/piscina 8. Câmaras existentes selecionadas das revisões anteriores, aplicadas ao Master atual; não foram reutilizadas fotografias antigas como renders atuais.

Galeria local com filtros Piso 0/Piso 1/Terraço, ampliação, navegação e acesso a originais Full HD. Três folhas de contacto para revisão global. É uma visita ao estado atual, não validação geométrica nem aprovação fotográfica final. Mantêm-se limitações anteriores: níveis provisórios, acesso ao terraço, dimensões livres da piscina, circulação junto ao mobiliário, acabamentos e produtos por confirmar. Sem novo Master redundante: origem continua Casa_Palma_Master_v27.blend.
'''
for rel in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/rel;p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n'+note,encoding='utf-8')
(R/'docs/OVERVIEW_V28.md').write_text('# Visita integral — 30 vistas\n'+note,encoding='utf-8')
(R/'history/summaries/2026-10-27-overview-v28.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8'));d['visual_revision_v28']={'master':'model/blender/Casa_Palma_Master_v27.blend','gallery':'model/visual-v28/index.html','images':30,'resolution':[1920,1080],'engine':'Cycles/OptiX','status':'current_state_survey_not_final_approval'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=R/'README.md';s=p.read_text(encoding='utf-8');s=s.replace('# CASA PALMA\n','# CASA PALMA\n\n> **Visita integral atual — v28:** [30 imagens Full HD Cycles/OptiX](model/visual-v28/index.html), renderizadas do [Master v27](model/blender/Casa_Palma_Master_v27.blend). [Notas e limitações](docs/OVERVIEW_V28.md). Estado atual de estudo, não aprovação final.\n',1);p.write_text(s,encoding='utf-8')
(O/'verification.json').write_text(json.dumps({'master_sha256':hashlib.sha256((R/'model/blender/Casa_Palma_Master_v27.blend').read_bytes()).hexdigest(),'count':30,'native_resolution':[1920,1080],'geometry_modified':False},indent=2))
print('30-image delivery documented')

