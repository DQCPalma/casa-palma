from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v34';views=json.loads((O/'views.json').read_text(encoding='utf-8-sig'))
s=(R/'model/visual-v33/index.html').read_text(encoding='utf-8').replace('v33','v34').replace('V33','V34').replace('TODAS · 10','TODAS · 6').replace('Pormenores corrigidos.','Exterior e ligações.')
s=re.sub(r'<p>Dez previews.*?</p>','<p>Seis previews Full HD Cycles/OptiX. Varandas com contornos extraídos do CAD; alturas e detalhes de guardas e floreiras são propostas visuais por validar. Inclui alinhamento da TV, lanterna e encontro do terraço.</p>',s)
fig=[]
for i,v in enumerate(views,1):
 g='terrace' if v['id'] in ['terrace-joint','lantern'] else v['floor'].lower();src='previews/'+v['id']+'.jpg';n=v['room'];fig.append(f'<figure data-group="{g}"><a href="{src}" data-title="{n}"><img loading="lazy" src="{src}" alt="{n}"></a><figcaption><span>{i:02d} / {n}</span><small>FULL HD · CYCLES / OPTIX · PREVIEW</small></figcaption></figure>')
s=re.sub(r'<main>.*?</main>','<main>'+''.join(fig)+'</main>',s,flags=re.S);(O/'index.html').write_text(s,encoding='utf-8')
notes='''# v34 — Exterior, alinhamentos e ligação ao terraço

Novo Master v34 sobre v33 preservado, executado em Blender MCP. Sem fotografias usadas como substituto de renders ou texturas. Addon Poliigon reutilizado (7760, FINISHED); modelação específica em bpy. Materiais de pedra, cerâmica e vegetação existentes, sem compras.

## Medidas e fontes
CAD original 2026.10.15 - RCC - Medidas Duplex Alterado.dxf, através de model/production/floor_geometry.json, escala previamente calibrada. Na imagem final do cliente distinguem-se três varandas e uma floreira no Piso 0.

|Elemento|Handle CAD|Largura|Projeção|
|---|---|---:|---:|
|Varanda 1|8CD132|1,650 m|1,097 m|
|Varanda 2|8CD134|1,639 m|1,097 m|
|Varanda 3|8CD136|1,650 m|1,097 m|
|Faixa floreira P0|8CD138|0,900 m|1,097 m|

Contornos guardados em cad-exterior-P0.json e respetivo diagrama. A planta não define as alturas: lajes propostas de Z=-0,20 a -0,04 m, guarda metálica até Z=0,99 m. Espessuras, desenho da guarda, fixações e capacidades de carga não são validados para execução. Vasos e vegetação são decoração proposta. Não foi criada varanda adicional perante o grande vão da suíte onde o CAD não fornece esse contorno.

Floreira da cozinha: largura 2,166 m do vão P1_V06 (9FB3555C). Projeção 0,650 m baseada na faixa exterior VIF 9FB35681/9FB35688; adaptada à fachada alinhada na v08, que se encontra em Y=3,966 m. Alturas Z=3,45–3,84 m são hipótese visual. A banda exterior do Piso 1 não foi tratada como varanda utilizável. A planta também assinala outra floreira, cujo desenvolvimento permanece fora desta correção específica da janela da cozinha. Não se declara a fachada integralmente validada: alinhamento entre pisos e projeção da cobertura continuam com pendências anteriores.

## Correções de interiores e terraço
TV, pedestal e base centrados em Y=1,2965 m, centro do móvel de 2,689 m. Quadro e relevos na parede posterior alinhados ao mesmo eixo.

Lanterna reposicionada junto à frente do muro/bloco da piscina, no intervalo que antecede o banco em L, centro X=5,36 / Y=-5,20 m. A base fica 3,4 cm afastada da face da piscina, preservando objetos existentes.

Patamar separado V08_THRESHOLD_LANDING arquivado. Laje do terraço prolongada cerca de 20 cm até Y=-2,33835578, face exterior da fachada. Faixa de pedra contínua de ligação e degraus com acabamento de pedra do terraço. Não se deslocou a piscina nem o banco; níveis e alturas da escada mantidos. A peça tinha material V08_V04_sill_stone apesar da aparência de madeira no viewport; foi substituída pela integração geométrica e acabamento solicitado. Encontro construtivo, drenagem e impermeabilização não dimensionados nesta revisão.

## Entrega
Seis previews 1920×1080 Cycles/OptiX, 64 samples e denoise, registo SHA256 em render-log.json. Master independente Casa_Palma_Master_v34.blend e script scripts/blender_exterior_v34.py. Previews de verificação, não aprovação fotográfica final ou projeto de execução.
'''
(R/'docs/CHANGES_V34.md').write_text(notes,encoding='utf-8');(R/'history/summaries/2026-10-28-v34.md').write_text(notes,encoding='utf-8')
p=R/'docs/STATUS.md';p.write_text('# Estado atual — Master v34 / 28 outubro 2026\n\n[Galeria exterior e correções](../model/visual-v34/index.html) · [Medidas, fontes e limites](CHANGES_V34.md). Três varandas CAD, floreiras P0 e cozinha, TV/quadro centrados, lanterna junto à piscina e ligação do terraço em pedra. Alturas exteriores propostas; fachada integral ainda não validada.\n\n---\n'+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
p=R/'docs/DECISION_LOG.md';p.write_text(p.read_text(encoding='utf-8-sig')+'\n\n## 2026-10-28 — v34\nUtilizador solicita varandas P0 segundo planta final e floreira exterior da cozinha; três contornos CAD reconstruídos, faixa estreita P0 tratada como floreira. Alturas e guardas propostas, não validadas. TV/quadro centrados, lanterna junto ao muro da piscina, patamar separado arquivado e terraço ligado à fachada em pedra sem mover piscina. Ver CHANGES_V34.md.\n',encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8-sig'));d['visual_revision_v34']={'status':'visual_proposal','master':'model/blender/Casa_Palma_Master_v34.blend','gallery':'model/visual-v34/index.html','balcony_plan_source_handles':['8CD132','8CD134','8CD136'],'exterior_heights_status':'working_assumption','facade_complete_validation':False};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=R/'README.md';s=p.read_text(encoding='utf-8-sig');p.write_text(s.replace('# CASA PALMA','# CASA PALMA\n\n> **Atual v34:** [Exterior e correções](model/visual-v34/index.html) · [Master Blender](model/blender/Casa_Palma_Master_v34.blend) · [Medidas e limites](docs/CHANGES_V34.md).',1),encoding='utf-8')
print('Gallery and notes ready')
