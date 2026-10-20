"""Geometric regression checks and issue map, independent of Blender implementation."""
import json,hashlib
from pathlib import Path
from collections import Counter
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'model/production/revision-02'
A=json.loads((OUT/'architecture.json').read_text(encoding='utf-8'))
C=json.loads((OUT/'components.json').read_text(encoding='utf-8'))
D=json.loads((ROOT/'model/production/floor_geometry.json').read_text(encoding='utf-8'))
assert hashlib.sha256((ROOT/A['source']).read_bytes()).hexdigest()==A['source_sha256']
wall={f:unary_union([Polygon(e['outline'],e['holes']) for e in A['walls'] if e['floor']==f]) for f in ['P0','P1']}
assert all(p.is_valid for p in wall.values())
assert all(e['source_handles'] for e in C['components'])
for o in A['openings']:assert wall[o['floor']].intersection(LineString(o['points'])).length<.0001,o['id']
# Regression gates: genuine door clearances must not be filled by wall inference.
clearances=[('P0',box(8.77,-2.33,9.65,-2.20)),('P0',box(7.16,-1.07,7.94,-.96)),('P0',box(3.925,-2.02,4.035,-1.25)),('P0',box(6.305,-2.02,6.435,-1.25)),('P1',box(-7.897,-2.63,-7.767,-1.91))]
for f,p in clearances:assert wall[f].intersection(p).area<.000001,(f,p.bounds)
for f in wall:
    old=unary_union([Polygon(e['outline']) for e in D['footprints'] if e['floor']==f])
    assert old.difference(wall[f].buffer(.00002)).area<1e-7
    assert A['coverage'][f]['coverage_ratio']>.99
for e in C['components']:
    p=Polygon(e['outline'],e['holes']);tris=[Polygon(t) for t in e['triangles']]
    assert p.symmetric_difference(unary_union(tris)).area<1e-8,e['id']
counts=dict(Counter(e['kind'] for e in C['components']))
issues=[
 {'id':'Q01','floor':'P0','xy':[10.4,-.5],'text':'Escada: degraus CAD parciais; continuidade e espelhos por resolver'},
 {'id':'Q02','floor':'P0','xy':[6.3,-1.6],'text':'Hall em L / arrumação sob escada: intenção ainda não compatibilizada'},
 {'id':'Q03','floor':'P0','xy':[5.2,3.35],'text':'Fachada: peitoris, vergas, caixilhos e alturas dos vãos por medir'},
 {'id':'Q04','floor':'P1','xy':[-1.4,0],'text':'Escada e vazio de laje: alinhamento entre pisos provisório'},
 {'id':'Q05','floor':'P1','xy':[-5.8,.5],'text':'Cobertura 2–3 m: direção da cumeeira e apoios não validados'},
 {'id':'Q06','floor':'P1','xy':[-7.5,-6],'text':'Terraço: contorno aberto interpretado; soleiras e guardas pendentes'},
 {'id':'Q07','floor':'P1','xy':[-9,1],'text':'Cozinha / escritório / jantar: CAD 2D preservado; volumes por compatibilizar'},
 {'id':'Q08','floor':'P1','xy':[-5,-2.7],'text':'Acesso ao terraço: vãos preservados; degraus, cotas e vergas pendentes'}]
fig,axes=plt.subplots(1,2,figsize=(16,10),layout='constrained')
for ax,f in zip(axes,['P0','P1']):
    for r in D['curves']:
        if r['floor']==f:
            ps=r['points'];ax.plot([p[0] for p in ps],[p[1] for p in ps],color='#9ca8a5',lw=.5)
    for e in A['walls']:
        if e['floor']==f:
            ps=e['outline'];ax.fill([p[0] for p in ps],[p[1] for p in ps],color='#557d70',alpha=.5)
    for issue in issues:
        if issue['floor']==f:
            x,y=issue['xy'];ax.scatter([x],[y],c='#de5c25',s=140);ax.text(x,y,issue['id'],ha='center',va='center',color='white',fontsize=8)
    for r in A['residual']:
        if r['floor']==f:
            ps=r['points'];ax.plot([p[0] for p in ps],[p[1] for p in ps],c='red',lw=3)
    ax.set_aspect('equal');ax.set_title(f+' | QUESTÕES EM ABERTO');ax.set_xlabel('m');ax.grid(alpha=.15)
fig.savefig(OUT/'unresolved-map.png',dpi=150);plt.close(fig)
result=dict(passed=True,checks=['source_sha256','valid_wall_unions','all_components_have_provenance','13_window_symbols_unobstructed','5_door_clearances_preserved','old_footprints_retained','over_99_percent_selected_wall_line_coverage','triangulation_exact_area'],counts=counts,issues=issues,coverage=A['coverage'],precision_grid_m=.00001)
(OUT/'geometry-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
