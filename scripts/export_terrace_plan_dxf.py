from pathlib import Path
import json,csv,html,hashlib
import ezdxf
from shapely.geometry import MultiPoint,Polygon
from shapely.ops import unary_union
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
R=Path(__file__).resolve().parents[1];O=R/'model/terrace-plan';D=json.loads((O/'inventory.json').read_text());A=D['objects'];by={o['name']:o for o in A}
doc=ezdxf.new('R2013');doc.units=6;doc.header['$INSUNITS']=6;doc.appids.new('CASA_PALMA');ms=doc.modelspace()
colors={'LAJE':8,'PISCINA':4,'CANTEIROS':3,'MOBILIARIO':30,'EQUIPAMENTO':5,'VIDRO':4,'DECORACAO':8,'COTAS':7,'TEXTO':7,'CONFLITOS':1}
for l,c in colors.items():doc.layers.new(l,dxfattribs={'color':c})
def layer(n):
 n=n.lower()
 if 'envelope' in n or 'step_' in n or 'connection' in n:return 'LAJE'
 if any(k in n for k in ['block','soil','lip','rim']):return 'CANTEIROS'
 if 'glass' in n or 'guard' in n:return 'VIDRO'
 if 'pool' in n:return 'PISCINA'
 if any(k in n for k in ['bench','seat','cushion','scatter','coffee','plinth']):return 'MOBILIARIO'
 if any(k in n for k in ['counter','sink','grill','fridge','shelf','tap','back']):return 'EQUIPAMENTO'
 return 'DECORACAO'
def poly(o):
 if 'faces' in o:
  ps=[Polygon(f).buffer(0) for f in o['faces'] if Polygon(f).area>1e-6];return unary_union(ps)
 return MultiPoint([p[:2] for p in o.get('points',[])]).convex_hull if o.get('points') else Polygon()
def drawpoly(p,l,name,offset=(0,0)):
 if p.geom_type=='MultiPolygon':
  for g in p.geoms:drawpoly(g,l,name,offset)
 elif p.geom_type=='Polygon':
  e=ms.add_lwpolyline([(x+offset[0],y+offset[1]) for x,y in list(p.exterior.coords)[:-1]],close=True,dxfattribs={'layer':l});e.set_xdata('CASA_PALMA',[(1000,name)])
  for ring in p.interiors:ms.add_lwpolyline([(x+offset[0],y+offset[1]) for x,y in ring.coords],close=True,dxfattribs={'layer':l})
def text(s,x,y,h=.09,l='TEXTO'):ms.add_text(s,dxfattribs={'height':h,'insert':(x,y),'layer':l})
def dim(p1,p2,base,angle=0):
 d=ms.add_linear_dim(base=base,p1=p1,p2=p2,angle=angle,dimstyle='EZDXF',override={'dimtxt':.075,'dimasz':.055,'dimgap':.025,'dimexo':.025,'dimexe':.04,'dimdec':3,'dimzin':0},dxfattribs={'layer':'COTAS'});d.render()
fig,ax=plt.subplots(figsize=(14,11));fills={'LAJE':'#efede7','PISCINA':'#c7dfdf','CANTEIROS':'#cad4bf','MOBILIARIO':'#e2d3be','EQUIPAMENTO':'#d4d3ce','VIDRO':'#deeeee','DECORACAO':'#efe8d9'}
geometry=[]
for o in A:
 if o['detail']:continue
 p=poly(o)
 if p.is_empty:continue
 l=layer(o['name']);drawpoly(p,l,o['name']);geometry.append((o,p,l))
for o,p,l in sorted(geometry,key=lambda x:x[0]['hi'][2]):
 for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
  if g.geom_type=='Polygon':ax.add_patch(Patch(list(g.exterior.coords),facecolor=fills[l],edgecolor='#55564d',linewidth=.35,alpha=.8))
# Named assemblies: all dimensions measured from extracted geometry.
def group(label,names):
 obs=[by[n] for n in names];lo=[min(o['lo'][i] for o in obs) for i in range(3)];hi=[max(o['hi'][i] for o in obs) for i in range(3)];return dict(label=label,names=names,lo=lo,hi=hi)
G=[]
def add(label,*names):G.append(group(label,list(names)))
add('Laje terrace / contorno CAD','V08_CAD_P1_TERRACE_ENVELOPE')
add('Bloco piscina incluindo canteiros','V12_POOL_integrated_block_left','V12_POOL_integrated_block_right','V12_POOL_integrated_block_rear','V09_POOL_rear_platform','V10_POOL_level_lateral_deck','V09_POOL_left_wall')
add('Agua util modelada','V09_POOL_water');add('Vidro frontal piscina','V09_POOL_glass');add('Patamar lateral','V10_POOL_level_lateral_deck');add('Degrau banco piscina','V10_POOL_sitting_step');add('Patamar traseiro','V09_POOL_rear_platform');add('Parede traseira','V10_POOL_rear_wall_250')
for n in ['V12_POOL_integrated_block_left','V12_POOL_integrated_block_right','V12_POOL_integrated_block_rear','V22_continuous_block','V23_east_block','V23_return_block','V23_pool_link_block']:add('Canteiro '+n.split('_')[-1],n)
add('Banco L completo','V21_bench_body','V21_bench_body.001','V21_bench_back_long','V21_bench_back_return');add('Banco L braco longo','V21_bench_body');add('Banco L retorno','V21_bench_body.001');add('Mesa centro','V21_coffee_base','V21_coffee_top')
add('Bancada exterior','V21_counter_plinth','V21_counter_carcass','V21_counter_top');add('Lavalouca','V21_sink_bottom','V21_sink_side','V21_sink_side.001','V21_sink_side.002','V21_sink_side.003');add('Barbecue','V21_grill_base','V21_grill_hood','V21_grill_handle');add('Frigorifico frente','V21_fridge_frame','V21_fridge_frame.001','V21_fridge_frame.002','V21_fridge_frame.003');add('Prateleira superior','V22_shelf_stone');add('Prateleira lateral','V24_oak_wall_ledge')
add('Chaise piscina',*[o['name'] for o in A if o['name'].startswith('V26_') and not o['detail']])
for n in ['V11_POOL_rear_seat_1','V11_POOL_rear_seat_2','V11_POOL_rear_seat_3']:add('Almofada traseira',n)
for n in ['V08_TERRACE_STEP_1','V08_TERRACE_STEP_2','V08_TERRACE_STEP_3','V34_terrace_stone_connection']:add('Acesso '+n.split('_')[-1],n)
for n in ['V25_lantern_frame','V22_lantern_frame','V22_lantern_frame.002','V24_wall_lantern_frame','V24_wall_lantern_frame.002']:add('Lanterna / implantacao',n)
# Main dimensions in original Blender world coordinates, metres.
for x1,x2,y,b in [(1.603191,7.980191,-2.338,-1.02),(1.603191,5.483191,-8.134,-8.7),(5.483191,7.980191,-5.134,-5.9),(2.923191,5.163191,-6.3,-6.3),(1.843191,2.843191,-5.784,-5.65)]:
 dim((x1,y),(x2,y),(x1,b));ax.annotate('',(x1,b),(x2,b),arrowprops=dict(arrowstyle='<->',lw=.7));ax.text((x1+x2)/2,b+.06,f'{x2-x1:.3f} m',ha='center',fontsize=8)
for y1,y2,x,b in [(-8.134,-2.338,1.603,.8),(-8.134,-5.334,1.603,1.05),(-5.134,-2.338,7.98,8.5),(-7.254,-5.414,4.1,4.1)]:
 dim((x,y1),(x,y2),(b,y1),90);ax.annotate('',(b,y1),(b,y2),arrowprops=dict(arrowstyle='<->',lw=.7));ax.text(b-.07,(y1+y2)/2,f'{y2-y1:.3f} m',rotation=90,ha='right',va='center',fontsize=8)
# IDs on main plan, detailed dimension panels to the right in DXF.
rows=[]
for i,g in enumerate(G,1):
 code=f'T{i:02}';lo,hi=g['lo'],g['hi'];w,d,h=[hi[k]-lo[k] for k in range(3)];cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
 rows.append([code,g['label'],f'{w:.3f}',f'{d:.3f}',f'{h:.3f}',f'{lo[2]-3.16:.3f}',f'{hi[2]-3.16:.3f}', '; '.join(g['names'])])
 if i in [2,3,6,7,8,16,19,20,26,30]:
  dx,dy={3:(.35,.35),6:(0,.13),16:(.7,.3),26:(0,.1)}.get(i,(0,0));text(code,cx+dx,cy+dy);ax.text(cx+dx,cy+dy,code,fontsize=8,ha='center',bbox=dict(facecolor='white',alpha=.8,pad=1,edgecolor='none'))
 ox=11+((i-1)%4)*8;oy=-((i-1)//4)*8;off=(ox-lo[0],oy-lo[1])
 for n in g['names']:drawpoly(poly(by[n]),layer(n),n,off)
 text(f'{code} {g["label"]}',ox,oy+max(d,1)+.6,.12);text(f'H={h:.3f} / Zbase={lo[2]-3.16:+.3f} / Ztopo={hi[2]-3.16:+.3f} m',ox,oy-.85,.09)
 dim((ox,oy),(ox+w,oy),(ox,oy-.35));dim((ox,oy),(ox,oy+d),(ox-.35,oy),90)
# Record conflicts without changing original geometry.
text('CASA PALMA | TERRACO | LEVANTAMENTO DO MODELO V34',1,-.3,.16)
text('Metros | Z=0 no pavimento do terraco (Blender Z=3.160) | 24-11-2026',1,-.6,.09)
text('Medidas do modelo, nao levantamento de obra. Ver mapa de pecas e conflitos.',1,-.8,.08)
text('CONFLITO: bloco +0.200 m alem da laje a tardoz',1.6,-8.48,.08,'CONFLITOS')
ms.add_line((1.603,-7.934),(5.483,-7.934),dxfattribs={'layer':'CONFLITOS'})
ax.plot([1.603,5.483],[-7.934,-7.934],'--',color='#bb433d',lw=1);ax.set(xlim=(.4,9),ylim=(-9.05,-.65));ax.set_aspect('equal');ax.axis('off');ax.set_title('CASA PALMA | Planta do terraço\nExtração Blender Master v34 · cotas em metros · 24 novembro 2026',loc='left',fontsize=16,pad=20)
fig.text(.13,.045,'ESTUDO MEDIDO NO MODELO — não é projeto de execução. Linha vermelha: limite da laje sob o bloco.\nContornos projetados; sobreposições por altura. IDs remetem ao mapa de peças.',fontsize=9)
fig.savefig(O/'planta_terraco.png',dpi=200,bbox_inches='tight');fig.savefig(O/'planta_terraco.svg',bbox_inches='tight');plt.close(fig)
doc.saveas(O/'Casa_Palma_Terraco_Cotado.dxf');check=ezdxf.readfile(O/'Casa_Palma_Terraco_Cotado.dxf');audit=check.audit();assert not audit.errors
with (O/'mapa_pecas.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.writer(f,delimiter=';');wr.writerow(['ID','Elemento','X_m','Y_m','Altura_m','Z_base_rel_m','Z_topo_rel_m','Objetos_Blender']);wr.writerows(rows)
with (O/'inventario_completo.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.writer(f,delimiter=';');wr.writerow(['Objeto','X_m','Y_m','H_m','Xmin','Ymin','Zmin','Xmax','Ymax','Zmax','Detalhe']);
 for o in A:wr.writerow([o['name']]+[round(o['hi'][i]-o['lo'][i],6) for i in range(3)]+o['lo']+o['hi']+[o['detail']])
notes='''# Planta cotada do terraço — extração Blender v34

24 novembro 2026. DXF R2013 em METROS (INSUNITS=6), cotas DIMENSION nativas, layers separados e XDATA CASA_PALMA com nomes Blender. Abrir no AutoCAD e usar ZOOM EXTENTS: planta geral à esquerda e fichas cotadas de conjuntos à direita. DWG não foi produzido. Coordenadas XY originais Blender mantidas; alturas relativas ao pavimento Z=3,160 m. SVG/PNG são vistas de consulta sem escala de impressão garantida. Os detalhes DXF medem X/Y e registam altura e níveis; CSV inclui todos os objetos extraídos, mesmo folhas e ferragens.

As silhuetas do recheio são projeções convexas individuais das malhas avaliadas (com modificadores); não são cortes arquitetónicos. Laje usa união das faces projetadas, preservando o L. Vegetação e microdetalhes omitidos do traço para legibilidade, mas incluídos no inventário; os canteiros estão desenhados. Equipamentos encobertos aparecem em projeção, separados por layers. Dimensões de peças inclinadas são envelopes mundiais, não medidas para fabrico. Não se mediram infraestruturas inexistentes no modelo.

## Divergências verificadas, sem alterações
- Bloco piscina incluindo canteiros: 3,880 × 2,800 m. A parede traseira acrescenta 0,100 m para fora deste bloco.
- Água útil modelada: 2,240 × 1,840 m, diferente dos 2,40 × 2,00 m anteriormente pedidos. Paredes de 0,08 m descontadas na construção do modelo; não assumir área útil aprovada.
- Bloco termina em Y=-8,134; laje em Y=-7,934: avanço de 0,200 m sem laje representada sob essa faixa. Requer compatibilização.
- Contorno da laje em L: largura máxima 6,377 m; profundidade máxima 5,596 m. Bloco estende a ocupação até 5,796 m. Estes são valores do modelo, não substituem as cotas CAD 2,50/3,88/2,80.
- Topo da piscina a +0,870 m sobre pavimento; água a +0,820 m; degrau/banco a +0,450 m. Altura nominal histórica ~0,72 m não equivale à altura exterior modelada.
- Acesso ao terraço: três pisos de 0,260 m e espelhos de 0,120 m; nível terraço +0,360 m face à sala, hipótese existente. Não certificado.

Master original preservado. Não foi alterada geometria, mobiliário ou medidas. Arquitetura, estrutura, guardas, drenagem e profundidade de plantação continuam sujeitos às validações existentes.
'''
(O/'LEIA_ME.md').write_text(notes,encoding='utf-8')
table='<table><thead><tr>'+''.join('<th>'+x+'</th>' for x in ['ID','Elemento','X (m)','Y (m)','H (m)','Base (m)','Topo (m)','Fonte Blender'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table>'
(O/'index.html').write_text('<meta charset="utf-8"><title>Casa Palma — planta terraço</title><style>body{font:16px system-ui;margin:40px;color:#333;background:#f6f3ed}img{max-width:100%}td,th{padding:8px;border-bottom:1px solid #ccc;text-align:left}td:last-child{font-size:10px}a{color:#365947}</style><h1>Terraço — planta cotada do modelo</h1><p>24 novembro 2026 · Master v34 · metros · estudo, não execução</p><p><a href="Casa_Palma_Terraco_Cotado.dxf">Descarregar DXF AutoCAD</a> · <a href="mapa_pecas.csv">Mapa de peças</a> · <a href="inventario_completo.csv">Inventário completo</a> · <a href="LEIA_ME.md">Divergências e método</a> · <a href="planta_terraco.svg">Planta vetorial SVG</a></p><p><b>Atenção:</b> água útil modelada 2,24 × 1,84 m; bloco avança 20 cm além da laje. Medidas extraídas, não corrigidas.</p><img src="planta_terraco.png">'+table,encoding='utf-8')
(O/'verification.json').write_text(json.dumps(dict(master=D['master'],master_sha256=D['sha256'],objects=len(A),dimensioned_groups=len(G),dxf_dimensions=len(ms.query('DIMENSION')),dxf_audit_errors=len(audit.errors)),indent=2))
print('DXF verified:',len(G),'groups,',len(ms.query('DIMENSION')),'dimensions')
