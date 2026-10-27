from pathlib import Path
import json,hashlib
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v24';A=json.loads((O/'annotations.json').read_text());out=O/'measured';out.mkdir(exist_ok=True)
notes={
'pool-plan':['PLANTA | Medidas do modelo Blender; vegetacao e mobiliario ocultos nesta vista.','Faixas: 0,24 + 1,00 + 2,40 + 0,24 = 3,88 m. Fundo: 2,00 + 0,40 + 0,20 = 2,60 m.','Agua livre: 2,24 x 1,84 m. Paredes provisorias: 8 cm. Canteiros: 24 cm laterais / 20 cm atras.'],
'pool-front':['FRENTE | Banco lateral a direita. Cotas relativas ao pavimento-base Z=3,16 m.','Topo: 0,87 m | banco: 0,45 m | agua/terra: 0,82 m | parede posterior: 2,50 m.','Vidro modelado: 2,24 x 0,59 m, espessura 3,2 cm (provisoria; nao dimensionada).'],
'pool-axon':['AXONOMETRIA | Conjunto piscina + plataformas + canteiros: 3,88 x 2,60 m.','Plataforma lateral: 1,00 m | faixa posterior: 0,40 m | profundidade de agua modelada: 0,719 m.','Os 2,60 m excluem a parede posterior de 10 cm. Nao sao medidas de fabrico validadas.']}
for ident,dims in A.items():
 fig=plt.figure(figsize=(16,11),dpi=120,facecolor='#f4f0e7');ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,1920);ax.set_ylim(1320,0);ax.axis('off');ax.imshow(Image.open(O/'previews'/f'{ident}.jpg'),extent=(0,1920,1080,0))
 for d in dims:
  a,b=d['a'],d['b'];assert all(0<=p[0]<=1920 and 0<=p[1]<=1080 for p in (a,b))
  ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='|-|',color='#efb95f',lw=2.2))
  x=(a[0]+b[0])/2;y=(a[1]+b[1])/2
  vertical=abs(a[0]-b[0])<10
  ax.text(x+(80 if vertical else 0),y-(22 if not vertical else 0),d['label'],ha='center',va='center',fontsize=13,color='white',bbox=dict(boxstyle='round,pad=.35',fc='#203438',ec='#efb95f'))
 for j,line in enumerate(notes[ident]):ax.text(65,1135+j*55,line,fontsize=13 if j else 16,color='#203438',va='center')
 fig.savefig(out/f'{ident}-cotado.png',dpi=120);plt.close(fig)
records=json.loads((O/'render-log.json').read_text());assert len(records)==5
for r in records:
 p=R/r['file'];assert list(Image.open(p).size)==r['resolution'];assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
note='''
## 27-10-2026 — v24: pavimento 120 cm, decoracao e auditoria dimensional da piscina

Pavimento alterado de modulo 60 para 120 cm; juntas 3 mm e recortes perimetrais, mantendo material mineral existente. Cada modulo substitui 2 x 2 anteriores. Modelo independente Master v24, originais preservados.

Muro junto ao vidro: prateleira estreita de carvalho (2,04 m de comprimento, 16 cm de projecao), suportes bronze, duas lanternas de vidro com velas e luz propria, vaso ceramico e taca. Geometria autoral Blender. Addon Poliigon reutilizou carvalho 7760 com resultado FINISHED, sem compras. Nao sao assets de lanternas comprados ao Poliigon.

Auditoria por bounding boxes mundiais dos objetos existentes, exportada para pool-measurements.json. Piscina inalterada, hash identico antes/depois. Cotas do MODELO, nao levantamento de obra ou desenho de fabrico aprovado:

| Elemento | Medida atual |
|---|---|
| Conjunto piscina, plataformas e canteiros | 3,88 x 2,60 m |
| Base da faixa piscina + lateral, sem canteiros/faixa posterior | 3,40 x 2,00 m |
| Faixa nominal de agua, incluindo paredes | 2,40 x 2,00 m |
| Agua livre modelada | 2,24 x 1,84 m |
| Profundidade do volume de agua | 0,719 m |
| Topo acima do pavimento-base | 0,87 m (0,866 m acima do novo revestimento) |
| Nivel de agua e terra | 0,82 m acima da base |
| Banco frontal lateral | 1,00 x 0,45 m; altura 0,45 m |
| Plataforma lateral nivelada | largura 1,00 m |
| Plataforma posterior | profundidade 0,40 m |
| Canteiros laterais | 0,24 m exteriores; terra livre 0,19 m |
| Canteiro posterior | 0,20 m exterior; terra livre 0,15 m |
| Parede posterior | altura 2,50 m; espessura 0,10 m |
| Painel de vidro | 2,24 x 0,59 m; espessura provisoria 0,032 m |

Discrepancia: os 3,00 m iniciais passaram a 3,40 m na faixa principal ao acrescentar 40 cm ao banco de 60 cm. O pedido de agua liquida 2,40 x 2,00 m nao e cumprido pelo modelo, que desconta duas paredes de 8 cm em cada direcao. Manter envelope 3,88 x 2,60, plataforma 1 m e canteiros indicados nao permite simultaneamente essa agua liquida com paredes positivas. Nao corrigir esta incompatibilidade escondendo espessuras. Cotas verticais e espessuras continuam propostas, nao validacao estrutural. Os 2,60 m excluem a parede traseira de 10 cm; incluindo-a o limite de profundidade e 2,70 m, sem remates salientes.

A vista frontal confirma banco a DIREITA, corrigindo leitura verbal anterior do agente. A chaise antiga integrada na piscina permanece, distinta da chaise nova v22 retirada na v23; nao foi modificada nesta auditoria.

Cinco previews Cycles/OptiX 1920x1080, 64 samples. Tres pranchas cotadas com projecao de coordenadas 3D sobre os renders: planta, frente, axonometria. Planta oculta vegetacao/mobiliario para leitura; restantes mostram conjunto. Nao declarar renders finais ou geometria aprovada. A profundidade radicular dos canteiros permanece indeterminada.
'''
for rel in ['docs/STATUS.md','docs/DECISION_LOG.md']:
 p=R/rel;p.write_text(p.read_text(encoding='utf-8').rstrip()+'\n'+note,encoding='utf-8')
(R/'docs/POOL_TERRACE_V24.md').write_text('# Piscina e terraco v24\n'+note,encoding='utf-8');(R/'history/summaries/2026-10-27-terrace-v24.md').write_text(note,encoding='utf-8')
p=R/'data/project.json';data=json.loads(p.read_text(encoding='utf-8'));data['visual_revision_v24']={'master':'model/blender/Casa_Palma_Master_v24.blend','gallery':'model/visual-v24/index.html','status':'visual_study_pending_validation','pool_unchanged':True,'water_free_m':[2.24,1.84],'water_requested_m':[2.4,2],'pool_envelope_m':[3.88,2.6],'top_above_base_m':.87,'paving_module_m':1.2,'conflict':'requested water dimensions incompatible with current nominal zones and 8cm walls'};p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
style='body{margin:0;background:#eee9df;color:#243738;font:18px Georgia}header,main{max-width:1280px;margin:auto;padding:35px}h1{font-size:48px}img{width:100%;display:block}figure{margin:30px 0;background:white}figcaption{padding:18px}a{color:#496c64}p{line-height:1.6}.note{background:#fff;padding:22px}'
html=f'<!doctype html><html lang="pt"><meta charset="utf-8"><title>Casa Palma v24 — piscina cotada</title><style>{style}</style><header><p>CASA PALMA / V24</p><h1>Piscina: medidas à vista</h1><p>Pavimento 120 × 120 cm e duas lanternas no muro. Medições do modelo existente, sem alterar a piscina.</p><a href="../blender/Casa_Palma_Master_v24.blend">Master Blender v24</a> · <a href="../../docs/POOL_TERRACE_V24.md">Relatório dimensional</a></header><main><p class="note"><b>Diferença a resolver:</b> água livre 2,24 × 1,84 m; o pedido era 2,40 × 2,00 m. Conjunto com plataformas/canteiros: 3,88 × 2,60 m. Topo: 87 cm acima do pavimento-base. As paredes de 8 cm são provisórias.</p>'
for ident in A:html+=f'<figure><a href="measured/{ident}-cotado.png"><img src="measured/{ident}-cotado.png"></a><figcaption>Vista cotada do modelo — PREVIEW · <a href="previews/{ident}.jpg">Render sem cotas</a></figcaption></figure>'
for ident,label in [('wall-decor','Muro: duas lanternas, carvalho, cerâmica e bronze'),('terrace-floor','Pavimento com módulo 120 × 120 cm')]:html+=f'<figure><a href="previews/{ident}.jpg"><img src="previews/{ident}.jpg"></a><figcaption>{label} — PREVIEW</figcaption></figure>'
(O/'index.html').write_text(html+'</main></html>',encoding='utf-8')
print('5 native renders verified; 3 dimension sheets; gallery and docs complete')
