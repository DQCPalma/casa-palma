"""Actual-geometry footprint checks, section diagrams and private local comparison gallery."""
import json,hashlib,html
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from shapely.geometry import Polygon
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
P=read(OUT/'parameters.json');V=read(OUT/'geometric-verification.json');checks=[]
for e in read(OUT/'footprint-projections.json'):
    unions=[]
    for key in ['source_faces','current_faces']:
        polygons=[Polygon(p) for p in e[key] if len(p)>2];polygons=[p if p.is_valid else p.buffer(0) for p in polygons if p.area>1e-10];unions.append(unary_union(polygons))
    error=unions[0].symmetric_difference(unions[1]).area;assert error<1e-4,(e['object'],error);checks.append({'object':e['object'],'footprint_symmetric_difference_m2':error})
(OUT/'footprint-verification.json').write_text(json.dumps({'passed':True,'components':checks,'scope':'Full projected base mesh footprints; cutters intentionally alter opening volumes, not wall placement.'},indent=2)+'\n',newline='\n')
# Section derived from checked Blender roof vertices, translated to CAD local and floor datum.
reg=P['registration']['P1'];pts=sorted(set((round(p[1]-reg[1],6),round(p[2]-reg[2],6)) for slope in V['roof_vertices'] for p in slope));ys,zs=zip(*pts);ym=(min(ys)+max(ys))/2
fig,ax=plt.subplots(figsize=(12,6));ax.plot(ys,zs,color='#283e3a',lw=4,label='v04 — corte transversal pela cobertura modelada');ax.plot([min(ys),max(ys)],[3,3],ls='--',color='#b87c62',label='v03 — corte na antiga cumeeira perpendicular');ax.plot([min(ys),max(ys)],[0,0],color='#353535',lw=2)
ax.add_patch(Rectangle((ym-.7,2.76),1.4,.04,color='#aa9a79'));ax.annotate('Faixa técnica 1,40 m / face inferior 2,76 m\nHipótese herdada do estudo web',(ym,2.78),(ym,2.25),ha='center',arrowprops={'arrowstyle':'->'},fontsize=9)
for y,h,label in [(min(ys),2,'2,00 m'),(ym,3,'3,00 m'),(max(ys),2,'2,00 m')]:
    ax.annotate('',(y,h),(y,0),arrowprops={'arrowstyle':'<->','color':'#49725b'});ax.text(y+.09,h/2,label,color='#356044')
ax.set(xlabel='Y CAD local / m — cumeeira paralela a X',ylabel='Altura acima do piso da sala / m',title='Casa Palma v04 — corte transversal\nOrientação corrigida; alturas aproximadas, não levantamento de obra',ylim=(-.15,3.5));ax.set_aspect('equal');ax.legend(loc='upper center',fontsize=8);ax.grid(alpha=.12);fig.tight_layout();fig.savefig(OUT/'section-roof.png',dpi=150);plt.close(fig)
w=next(w for w in P['windows'] if w['id']=='P1_V08');y=w['y'];fig,ax=plt.subplots(figsize=(11,5))
ax.plot([y,ym],[2,3],lw=4,color='#35483e');ax.plot([y-.5,y],[.36,.36],color='#736957',lw=5)
for i in range(3):
    yy=y+(3-i)*.26;ax.add_patch(Rectangle((yy-.26,0),.26,(i+1)*.12,facecolor='#d4c9af',edgecolor='#655e50'))
ax.plot([y,y],[.36,2],lw=5,color='#426c7a');ax.plot([y+.78,y+2],[0,0],lw=3,color='#555');ax.annotate('',(y-.18,1.955),(y-.18,.405),arrowprops={'arrowstyle':'<->','color':'#b13d28'});ax.text(y-.22,1.15,'1,55 m livres\nCONFLITO',ha='right',color='#b13d28',weight='bold');ax.text(y+.55,.55,'3 × 0,12 m: hipótese\nPisos de 0,26 m: CAD',fontsize=10);ax.text(y-.45,.15,'Terraço\n+0,36 m?',ha='center');ax.text(y+1.3,.12,'Sala ±0,00');ax.set(xlim=(y-.9,y+2),ylim=(-.1,2.7),xlabel='Y CAD local / m',ylabel='Altura acima da sala / m',title='Encontro sala–terraço: geometria de revisão, NÃO acesso validado\nCliente confirmou 2,00 m acima do piso da sala; falta confirmar desnível e altura real do vão');ax.grid(alpha=.12);fig.tight_layout();fig.savefig(OUT/'section-access-conflict.png',dpi=150);plt.close(fig)
panels=[('Cobertura v03 — câmara correspondente','v03-roof-matched.png'),('Cobertura v04 — cumeeira corrigida','v04-roof.png'),('Sala v03','../hybrid-v03/cycles-living-pilot.png'),('Sala v04 — mesma câmara','v04-living.png'),('Cozinha v03','../hybrid-v03/cycles-kitchen-pilot.png'),('Cozinha v04 — mesma câmara','v04-kitchen.png'),('Corte transversal / alturas provisórias','section-roof.png'),('Conflito de altura no acesso','section-access-conflict.png'),('Vão visto do interior','v04-terrace-interior.png'),('Vão visto do exterior','v04-terrace-exterior.png'),('Soleira e patamar — hipótese','v04-threshold.png'),('Duplex com cobertura','v04-duplex-roof.png'),('Planta P0','v04-plan-P0.png'),('Axonometria P0','v04-axon-P0.png'),('Planta P1','v04-plan-P1.png'),('Axonometria P1','v04-axon-P1.png')]
page='<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma v04</title><style>body{margin:36px;background:#f2eee5;color:#26382f;font:17px system-ui}h1{font-weight:400}p{max-width:1100px;line-height:1.6}.notice{background:#f3ddd1;border-left:5px solid #a34c30;padding:18px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:22px}figure{margin:0;background:white;padding:12px}img{width:100%}figcaption{padding:8px}</style><h1>CASA PALMA / Master v04</h1><p>Cobertura reconstruída e caixilharias diferenciadas, com comparações v03/v04. Aberturas testadas nas paredes e coordenadas CAD preservadas. A galeria é local; nenhuma versão pública foi publicada.</p><p class="notice"><b>Revisão arquitetónica ainda não validada:</b> com cobertura a 2,00 m sobre a sala e terraço hipotético a +0,36 m, a porta tem apenas 1,55 m úteis. O corte torna o conflito explícito. Escada/patamar, alturas de vãos, tipologias finais e guarda exterior também permanecem pendentes.</p><main>'
for title,file in panels:page+=f'<figure><a href="{file}"><img loading="lazy" src="{file}" alt="{html.escape(title)}"></a><figcaption>{html.escape(title)}</figcaption></figure>'
page+='</main><p><a href="../../docs/ARCHITECTURE_V04.md">Relatório técnico</a> · <a href="geometric-verification.json">Testes e falhas conhecidas</a></p></html>'
(OUT/'index.html').write_text(page,encoding='utf-8',newline='\n');print('Footprints verified',len(checks),'max area difference',max(c['footprint_symmetric_difference_m2'] for c in checks))
