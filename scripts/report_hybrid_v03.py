"""Conservative interference screening, CAD overlays, integrity tests and local gallery."""
import json,hashlib,itertools,html
from pathlib import Path
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/hybrid-v03'
P=json.loads((OUT/'placement.json').read_text());B=json.loads((OUT/'bounds.json').read_text());C=json.loads((ROOT/'model/production/revision-02/components.json').read_text())
groups=defaultdict(list)
for b in B:groups[b['assembly']].append(b)
candidates=[]
for an,bn in itertools.combinations(groups,2):
    aa,bb=groups[an],groups[bn]
    if aa[0]['floor']!=bb[0]['floor']:continue
    overlaps=[]
    for a,b in itertools.product(aa,bb):
        lengths=[min(a['bounds'][1][i],b['bounds'][1][i])-max(a['bounds'][0][i],b['bounds'][0][i]) for i in range(3)]
        if min(lengths)>.005:
            v=lengths[0]*lengths[1]*lengths[2]
            if v>.0001:overlaps.append({'a':a['id'],'b':b['id'],'bbox_overlap_m3':v})
    if overlaps:candidates.append({'a':an,'b':bn,'max_bbox_overlap_m3':max(o['bbox_overlap_m3'] for o in overlaps),'pairs':overlaps,'status':'candidate_only_may_be_intentional_contact_or_bbox_false_positive'})
candidates.sort(key=lambda x:-x['max_bbox_overlap_m3'])
for f in [0,1]:
    fig,ax=plt.subplots(figsize=(13,9));reg=C['registration']['P'+str(f)]
    for e in C['components']:
        if e['floor']!='P'+str(f) or e['kind'] not in ['wall','slab','terrace','opening_proxy']:continue
        pts=[(x+reg[0],y+reg[1]) for x,y in e['outline']]
        ax.add_patch(Patch(pts,facecolor='#343d3a' if e['kind']=='wall' else '#b8dbe5' if e['kind']=='opening_proxy' else '#f3eee4',edgecolor='#343d3a',linewidth=.5,zorder=3 if e['kind']=='wall' else 0))
    for name,items in groups.items():
        if items[0]['floor']!=f:continue
        area=unary_union([box(b['bounds'][0][0],b['bounds'][0][1],b['bounds'][1][0],b['bounds'][1][1]) for b in items])
        red=any(b['status']=='conflict_requires_review' for b in items)
        for g in getattr(area,'geoms',[area]):
            if not hasattr(g,'exterior'):continue
            ax.add_patch(Patch(list(g.exterior.coords),facecolor='#dc7053' if red else '#a6ba9d',edgecolor='#b74425' if red else '#497052',alpha=.4,linewidth=.5))
        if items[0]['kind'] in ['bed','sofa','island','stair','kids_wardrobe','pool','masterWardrobe']:
            ax.annotate(name,(area.centroid.x,area.centroid.y),fontsize=7,ha='center')
    ax.autoscale();ax.set_aspect('equal');ax.grid(alpha=.15);ax.set_xlabel('X / m');ax.set_ylabel('Y / m');ax.set_title(f'Casa Palma P{f} — CAD + envelopes dos objetos recuperados\nVerde: implantação provisória · Vermelho: coleção de revisão · Não valida folgas')
    fig.tight_layout();fig.savefig(OUT/f'CAD-overlay-P{f}.png',dpi=140);plt.close(fig)
preserved=[]
for name in ['recovery-manifest.json','production-manifest.json','production-v02-manifest.json']:
    data=json.loads((ROOT/'data/audit'/name).read_text())
    for e in data['files']:
        p=ROOT/e['path'];digest=hashlib.sha256(p.read_bytes()).hexdigest();assert digest==e['sha256'],p
        preserved.append(e['path'])
report={'bbox_interference_candidates':candidates,'candidate_count':len(candidates),'preserved_manifest_files':len(preserved),'limitations':['Bounding boxes are conservative: contact, containment and table/chair combinations can be intentional.','Not a solid intersection or clearance certification.','Review CAD openings/door swings, stair landing, roof closure, terrace guard, vertical levels and child bedroom clearances before design validation.']}
(OUT/'review-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
panels=[('Website v1.6 — captura real local','../web-v16/website-original-P1.png'),('Web v1.6 — importação fiel Blender','../web-v16/blender-P1.png'),('Arquitetura CAD v02','CAD-v02-P1.png'),('Master híbrido v03 — provisório','hybrid-P1.png'),('Piso 0 mobilado','hybrid-P0.png'),('Duplex — sobreposição provisória','hybrid-duplex.png'),('CAD + implantação P0','CAD-overlay-P0.png'),('CAD + implantação P1','CAD-overlay-P1.png'),('Sala — piloto Cycles 1280 × 900','cycles-living-pilot.png'),('Cozinha — piloto Cycles 1280 × 900','cycles-kitchen-pilot.png')]
page='<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma — revisão v03</title><style>body{margin:40px;background:#f3efe5;color:#343d32;font:17px system-ui}h1{font-weight:400}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(480px,1fr));gap:24px}figure{margin:0;background:white;padding:12px}img{width:100%;height:auto}figcaption{padding:8px}p{max-width:1000px;line-height:1.5}</style><h1>CASA PALMA / Master v03</h1><p>Migração do código original v1.6 para Blender e integração provisória com CAD. As quatro primeiras imagens documentam as quatro etapas; enquadramentos web e CAD não são idênticos. CAD v02 e híbrido usam o mesmo enquadramento. Alturas, escada, cobertura e compatibilização de interiores continuam por validar. Pilotos Cycles são estudos iniciais, não renders finais.</p><main>'
for title,file in panels:page+=f'<figure><a href="{file}"><img loading="lazy" src="{file}" alt="{html.escape(title)}"></a><figcaption>{html.escape(title)}</figcaption></figure>'
page+='</main><p><a href="../../docs/HYBRID_V03.md">Relatório técnico</a> · <a href="review-report.json">Pendências e candidatos a interferência</a></p></html>'
(OUT/'index.html').write_text(page,encoding='utf-8',newline='\n')
print(json.dumps({'preserved_files':len(preserved),'bbox_candidate_pairs':len(candidates),'gallery':str(OUT/'index.html')}))
