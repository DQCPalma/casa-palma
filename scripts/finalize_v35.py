from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v35'
logs=json.loads((O/'render-log.json').read_text(encoding='utf-8-sig'));assert len(logs)==38,'Finish renders first'
notes='''# Visita v35 — 38 vistas Full HD do Master v34

Produção nativa Blender concluída em 6 novembro 2026: Cycles, GPU OptiX NVIDIA RTX 4090, 1920 × 1080, 64 samples e denoise. Não são fotografias reais ou imagens geradas por IA. Todas as imagens foram renderizadas novamente do Master v34; não se copiaram os JPEG da visita v32.

Quatro enquadramentos por espaço: hall/escadas, suíte principal, quarto das crianças, sala, cozinha, jantar, escritório e terraço (32). Duas vistas por WC: principal, crianças e social (6). Total 38. Uma vista do hall substituída pela câmara do corredor para mostrar o roupeiro da revisão v33.

Correções v33–v34 presentes: portas brancas, roupeiro do hall, alinhamentos da suíte, duche principal invertido, bancos junto ao balcão, TV centrada no móvel entre postes e quadro no mesmo eixo, varandas CAD, floreira da cozinha, lanterna junto à piscina e ligação em pedra do terraço. Galeria de detalhes exteriores preservada em visual-v34.

## Evidência e limites
Galeria local visual-v35/index.html; ficheiros JPEG originais em previews; render-log.json com resolução, motor, dispositivo, duração e SHA256 por imagem; source.json identifica o master por hash. Cinco folhas de contacto para verificação visual, geradas dos renders. Scripts de renderização e verificação versionados.

O lote representa o estado atual do modelo. Mantêm-se as hipóteses geométricas e construtivas documentadas em CHANGES_V34.md e revisões anteriores, incluindo guardas e alturas exteriores, alinhamento vertical dos pisos e acesso ao terraço. O cenário exterior é simplificado e a iluminação/interiores ainda têm qualidade de estudo. Não se declara aprovação final fotográfica, técnica ou para fabrico.
'''
(R/'docs/OVERVIEW_V35.md').write_text(notes,encoding='utf-8');(R/'history/summaries/2026-11-06-v35.md').write_text(notes,encoding='utf-8')
p=R/'docs/STATUS.md';p.write_text('# Estado atual — Visita v35 / 6 novembro 2026\n\n[38 imagens Full HD](../model/visual-v35/index.html) do Master v34, Cycles/OptiX, quatro por espaço e duas por WC. [Evidência e limites](OVERVIEW_V35.md). Correções v34 preservadas e versionadas.\n\n---\n'+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
p=R/'docs/DECISION_LOG.md';p.write_text(p.read_text(encoding='utf-8-sig')+'\n\n## 2026-11-06 — Visita integral v35\nPedido de 38 enquadramentos após correções: novo lote do Master v34, Full HD Cycles/OptiX, quatro por espaço e duas por WC. Geometria não alterada na passagem de renderização. Ver OVERVIEW_V35.md.\n',encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8-sig'));d['visual_revision_v35']={'status':'rendered_study','master':'model/blender/Casa_Palma_Master_v34.blend','gallery':'model/visual-v35/index.html','full_hd_renders':38,'date':'2026-11-06','engine':'CYCLES','device':'OPTIX'};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=R/'README.md';s=p.read_text(encoding='utf-8-sig');p.write_text(s.replace('# CASA PALMA','# CASA PALMA\n\n> **Visita atual v35:** [38 imagens Full HD Cycles/OptiX](model/visual-v35/index.html) · [Notas](docs/OVERVIEW_V35.md). Renderizadas em 6 novembro 2026 do Master v34.',1),encoding='utf-8')
p=O/'source.json';d=json.loads(p.read_text());d['status']='38 renders completed and visually reviewed';p.write_text(json.dumps(d,indent=2),encoding='utf-8')
