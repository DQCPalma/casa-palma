from pathlib import Path
import json,re
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v33'
views=json.loads((O/'views.json').read_text(encoding='utf-8-sig'))
html=(R/'model/visual-v32/index.html').read_text(encoding='utf-8-sig')
html=html.replace('V32','V33').replace('v32','v33').replace('Visita integral','Correções de interiores').replace('VISITA COMPLETA','CORREÇÕES VERIFICADAS').replace('A casa, de todos os lados.','Pormenores corrigidos.')
html=re.sub(r'<p>38 enquadramentos.*?</p>','<p>Dez previews nativas Blender, Cycles/OptiX, 1920 × 1080: portas, roupeiros, cozinha, duche, móvel TV e lanterna. Propostas visuais, não desenhos de fabrico.</p>',html)
html=html.replace('TODAS · 38','TODAS · 10')
fig=[]
for i,v in enumerate(views,1):
 group='terrace' if v['id']=='terrace' else v['floor'].lower();name=v['room'];src='previews/'+v['id']+'.jpg'
 fig.append(f'<figure data-group="{group}"><a href="{src}" data-title="{name}"><img loading="lazy" src="{src}" alt="{name}"></a><figcaption><span>{i:02d} / {name}</span><small>FULL HD · CYCLES / OPTIX · PREVIEW</small></figcaption></figure>')
html=re.sub(r'<main>.*?</main>','<main>'+''.join(fig)+'</main>',html,flags=re.S)
(O/'index.html').write_text(html,encoding='utf-8')
notes='''# v33 — Correções de carpintaria, cozinha, duche e terraço

Master v32 preservado; novo Casa_Palma_Master_v33.blend gravado pela ligação Blender MCP.

## Alterações executadas
- Cinco folhas de porta CAD do Piso 0 em lacado branco, com novas maçanetas pretas dos dois lados. Material de lacado existente reutilizado.
- Roupeiro anterior do corredor arquivado. Novo conjunto com portas voltadas ao hall, 1,975 m de comprimento, de X=5,175 a 7,150 m; quatro portas brancas e puxadores pretos. Abertura na divisória feita com modificador booleano reversível. Profundidade do nicho/modelo 0,920 m e topo 2,500 m: dimensões da proposta, não levantamento de obra. Roupeiro da entrada do quarto infantil preservado.
- Portas superiores centrais da cabeceira avançadas 12 cm; as do conjunto TV avançadas 29 cm, alinhadas com os planos frontais laterais. Caixas ajustadas.
- Vidro e perfil do duche do WC principal invertidos no eixo longitudinal da base, após identificação explícita pelo utilizador. Base e restantes equipamentos preservados.
- Móvel TV da sala alargado a 2,689 m, entre Y=-0,048 e 2,641 m, de poste a poste.
- Bancos do balcão junto à janela avançados 43 cm: cerca de 20,8 cm do assento ficam sob o tampo. Mantidos os componentes e materiais existentes.
- Lacuna de 24,88 cm entre o término do conjunto dos eletrodomésticos e o fim da parede do WC preenchida com módulo de arrumação e remate superior ajustado ao teto. Forno e microondas mantêm dimensões.
- Lanterna do chão deslocada para junto do fim do banco em L, entre banco e piscina; centro aproximado X=5,44, Y=-4,04 m. Piscina preservada.

## Processo e evidência
Geometria à medida criada/editada em bpy. Addon Poliigon executado com material já disponível 7760, sem compra; não é autor da geometria. Dez previews Cycles/OptiX Full HD, 64 samples, denoise, com ficheiros e SHA256 em render-log.json. São renders do modelo, não fotografias reais nem aprovação final de qualidade fotográfica.

Reprodução sobre v32: blender_corrections_v33.py, blender_qa_v33.py, blender_shower_v33.py, blender_lantern_v33.py e blender_render_v33.py, por esta ordem. Scripts de alteração destinam-se a uma execução sobre a versão indicada, não são cumulativamente idempotentes.

Ferragens, aberturas de portas, profundidade útil dos armários e solução construtiva da divisória requerem validação para fabrico. Não se alterou a classificação técnica das hipóteses anteriores.
'''
(R/'docs/CHANGES_V33.md').write_text(notes,encoding='utf-8')
p=R/'docs/STATUS.md';p.write_text('# Estado atual — Master v33 / 28 outubro 2026\n\n[Galeria das correções](../model/visual-v33/index.html) · [Alterações e limites](CHANGES_V33.md). Dez previews Full HD Cycles/OptiX. Portas brancas, roupeiro voltado ao hall, frentes da suíte alinhadas, duche principal invertido, móvel TV entre postes, bancos recuados sob o balcão, remate da cozinha e lanterna junto ao banco. Visita integral anterior preservada em v32.\n\n---\n'+p.read_text(encoding='utf-8-sig'),encoding='utf-8')
p=R/'docs/DECISION_LOG.md';p.write_text(p.read_text(encoding='utf-8-sig')+'\n\n## 2026-10-28 — v33\nPedido explícito: portas P0 brancas com maçanetas; roupeiro com acesso pelo hall; alinhamento frontal dos superiores da suíte; duche identificado como WC principal; TV de poste a poste; bancos parcialmente sob balcão; cozinha sem lacuna junto ao WC; lanterna no fim do banco L. Executado em novo master. Ver CHANGES_V33.md para dimensões e limites. Acabamento branco e orientação do acesso são decisões do utilizador; geometria construtiva continua proposta a validar.\n',encoding='utf-8')
p=R/'data/project.json';d=json.loads(p.read_text(encoding='utf-8-sig'));d['visual_revision_v33']={'status':'visual_proposal','master':'model/blender/Casa_Palma_Master_v33.blend','gallery':'model/visual-v33/index.html','full_hd_previews':10,'shower_selected_by_user':'WC principal','corridor_wardrobe_width_m':1.975,'living_tv_cabinet_width_m':2.689};p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(R/'history/summaries/2026-10-28-v33.md').write_text(notes,encoding='utf-8')
print('Gallery and documentation generated')
