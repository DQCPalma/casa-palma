from pathlib import Path
import json,csv
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
from shapely.geometry import Polygon,MultiPoint
from shapely.ops import unary_union
R=Path(__file__).resolve().parents[1];O=R/'model/terrace-plan';A=json.loads((O/'inventory.json').read_text())['objects'];by={o['name']:o for o in A}
fig=plt.figure(figsize=(30,25),facecolor='#faf8f3');fig.text(.035,.965,'CASA PALMA  /  TERRAÇO',fontsize=32,color='#29493d',weight='bold');fig.text(.035,.942,'Planta visual completa · medidas do Blender v34 · metros · 24 novembro 2026',fontsize=17)
def shape(o):
 if 'faces' in o:return unary_union([Polygon(f).buffer(0) for f in o['faces'] if Polygon(f).area>1e-6])
 return MultiPoint([p[:2] for p in o.get('points',[])]).convex_hull

def draw(ax,filter):
 for o in sorted(A,key=lambda x:x['hi'][2]):
  if o['detail'] or not o.get('points') or not filter(o['name']):continue
  n=o['name'].lower();col='#c5d4be' if any(k in n for k in ['block','soil','lip','rim']) else '#c2dfe2' if any(k in n for k in ['pool','glass','guard']) else '#decdb7' if any(k in n for k in ['bench','seat','scatter','coffee','v26']) else '#e5e3dc';p=shape(o)
  for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
   if g.geom_type=='Polygon':ax.add_patch(Patch(list(g.exterior.coords),facecolor=col,edgecolor='#62685f',lw=.4))
 ax.set_aspect('equal');ax.axis('off')
def hd(ax,x1,x2,y,label=None,fs=11):
 ax.annotate('',(x1,y),(x2,y),arrowprops=dict(arrowstyle='<->',lw=.8,color='#244b41'));ax.text((x1+x2)/2,y+.035,label or f'{x2-x1:.3f}',ha='center',va='bottom',fontsize=fs,color='#244b41',bbox=dict(facecolor='#faf8f3',edgecolor='none',pad=.3))
def vd(ax,y1,y2,x,label=None,fs=11):
 ax.annotate('',(x,y1),(x,y2),arrowprops=dict(arrowstyle='<->',lw=.8,color='#244b41'));ax.text(x-.035,(y1+y2)/2,label or f'{y2-y1:.3f}',ha='right',va='center',rotation=90,fontsize=fs,color='#244b41',bbox=dict(facecolor='#faf8f3',edgecolor='none',pad=.3))
def label(ax,n,t,xytext):
 o=by[n];p=[(o['lo'][i]+o['hi'][i])/2 for i in range(2)];ax.annotate(t,p,xytext,fontsize=10,ha='left',va='center',arrowprops=dict(arrowstyle='-',lw=.6),bbox=dict(facecolor='#faf8f3',edgecolor='#b8c6b3',boxstyle='round,pad=.4'))
ax=fig.add_axes([.035,.34,.57,.58]);draw(ax,lambda n:True);ax.set_xlim(-.95,9);ax.set_ylim(-9,-.8)
hd(ax,1.603191,7.980191,-1.05,'6,377 · largura máxima da laje',13);hd(ax,1.603191,5.483191,-8.65,'3,880 · bloco piscina',12);vd(ax,-8.134,-2.338,.95,'5,796 · ocupação até ao bloco',12);vd(ax,-8.134,-5.334,1.2,'2,800',12);vd(ax,-5.134,-2.338,8.45,'2,796',12);hd(ax,5.483191,7.980191,-5.85,'2,497',12)
label(ax,'V12_POOL_integrated_block_left','C1  2,800 × 0,240\nTerra: 2,750 × 0,190',(-.9,-6.6));label(ax,'V12_POOL_integrated_block_right','C2  2,800 × 0,240\nTerra: 2,750 × 0,190',(5.8,-7.0));label(ax,'V12_POOL_integrated_block_rear','C3  3,400 × 0,200\nTerra: 3,350 × 0,150',(5.8,-8.2));label(ax,'V22_continuous_block','C4  2,794 × 0,240\nTerra: 2,794 × 0,186',(-.9,-3.5));label(ax,'V23_east_block','C5  2,551 × 0,240\nTerra: 2,551 × 0,190',(5.9,-1.7));label(ax,'V23_return_block','C6  2,260 × 0,240\nTerra: 2,260 × 0,190',(6.0,-6.25));label(ax,'V23_pool_link_block','C7  0,480 × 0,240\nTerra: 0,480 × 0,190',(5.8,-7.6))
ax.text(4,-6.2,'ÁGUA ÚTIL\n2,240 × 1,840\nNível +0,820',ha='center',fontsize=12);ax.text(2.9,-3.65,'BANCADA\n2,340 × 0,640\nTopo +0,905',ha='center',fontsize=12);ax.text(6.5,-4,'MESA\n0,750 × 0,650\nH 0,360',ha='center',fontsize=9)
ax.plot([1.603,5.483],[-7.934,-7.934],'--',color='#ad4235',lw=1.5)
# Enlargements with arrows, all extracted footprints.
a=fig.add_axes([.64,.715,.32,.205]);draw(a,lambda n:n.startswith('V21_') and any(k in n for k in ['bench','scatter','coffee']));a.set_xlim(5.15,8.3);a.set_ylim(-5.25,-2.2);a.set_title('A  /  BANCO EM L + MESA',loc='left',fontsize=16,weight='bold');hd(a,5.58,7.73,-5.1,'2,150');vd(a,-4.85,-2.64,8.05,'2,210');hd(a,7.05,7.73,-2.5,'0,680');hd(a,6.88,7.05,-3.05,'0,170',9);vd(a,-4.17,-3.82,5.95,'0,350',9);a.text(5.25,-2.7,'Assento +0,480\nCostas +0,850\nBase +0,110',fontsize=10)
a=fig.add_axes([.64,.52,.32,.17]);draw(a,lambda n:'POOL' in n or n.startswith('V26_'));a.set_xlim(1.2,5.9);a.set_ylim(-8.45,-5);a.set_title('B  /  PISCINA + PATAMAR TRASEIRO',loc='left',fontsize=16,weight='bold');hd(a,1.843,5.243,-8.35,'3,400 · patamar traseiro');vd(a,-7.934,-7.334,5.65,'0,600');hd(a,1.843,2.843,-5.2,'1,000');a.text(3.15,-6.2,'3 almofadas: 0,720 × 0,360 × 0,110\nEntre almofadas: 0,040\nFaixa disponível: 2,400 × 0,600\nTopo patamar: +0,870',fontsize=9);a.text(1.2,-6.5,'Degrau\n1,000 × 0,450\nH 0,450',fontsize=9)
a=fig.add_axes([.64,.365,.32,.13]);draw(a,lambda n:n.startswith(('V21_','V22_')) and any(k in n for k in ['counter','sink','grill','fridge','shelf','tap']) and by[n]['lo'][0]<4.2 and by[n]['lo'][1]>-3.4);a.set_xlim(1.4,4.45);a.set_ylim(-3.65,-2.2);a.set_title('C  /  BANCADA + EQUIPAMENTOS',loc='left',fontsize=16,weight='bold');hd(a,1.74,4.08,-3.48,'2,340');vd(a,-3.18,-2.54,4.3,'0,640');a.text(1.75,-2.38,'Lava-loiça 0,410 × 0,390 | Grill 0,800 × 0,648',fontsize=9)
# Full dimensional schedule on same sheet, split into two blocks.
rows=list(csv.reader((O/'mapa_pecas.csv').open(encoding='utf-8-sig'),delimiter=';'))[1:]
for k in range(2):
 a=fig.add_axes([.035+k*.48,.075,.455,.255]);a.axis('off');data=[]
 for row in rows[k*19:(k+1)*19]:
  if 9<=int(row[0][1:])<=15:row[1]='C'+str(int(row[0][1:])-8)+' - canteiro'
  if int(row[0][1:])>=34:row[1]='Lanterna - base / implantação'
  data.append(row[:7])
 t=a.table(cellText=data,colLabels=['ID','Elemento','X (m)','Y (m)','H (m)','Base Z','Topo Z'],colWidths=[.06,.37,.11,.11,.11,.12,.12],loc='upper left',cellLoc='left');t.auto_set_font_size(False);t.set_fontsize(9);t.scale(1,1.55)
 for (r,c),cell in t.get_celld().items():cell.set_edgecolor('#ccd1c8');cell.set_linewidth(.4);cell.set_facecolor('#dfe7dc' if r==0 else '#faf8f3')
fig.text(.035,.055,'LEITURA: X/Y são eixos da planta. Z=0 no piso do terraço. Canteiros: topo bordo +0,870; terra +0,820 a +0,822. Profundidade de substrato não definida.',fontsize=11)
fig.text(.035,.038,'A CONFIRMAR: água útil diferente do pedido nominal; bloco avança 0,200 m além da laje (linha vermelha). Equipamentos e folgas não validados para execução.',fontsize=11,color='#a33f32')
fig.text(.035,.021,'T34–T38: apenas dimensões da moldura inferior das lanternas; alturas totais no caderno PDF. Vegetação decorativa omitida para legibilidade. Prancha sem escala de impressão fixa.',fontsize=10)
fig.savefig(O/'planta_terraco_todas_medidas.png',dpi=220);fig.savefig(O/'planta_terraco_todas_medidas.svg');plt.close(fig)
print('Created 6600 x 5500 visual sheet')
