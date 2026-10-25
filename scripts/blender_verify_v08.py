"""Measure actual live meshes: roof datum, aligned facade, windows and pool enclosure."""
import bpy,json,hashlib
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08'
def bb(o):
 v=[o.matrix_world@Vector(c) for c in o.bound_box];return [[min(p[i] for p in v) for i in range(3)],[max(p[i] for p in v) for i in range(3)]]
checks=[]
def check(name,ok,value):checks.append(dict(name=name,passed=bool(ok),measured=value))
for side,y in enumerate((-2.03835578,3.81564301882)):
 o=bpy.data.objects['V08_ROOF_SLOPE_'+str(side)];vs=[o.matrix_world@v.co for v in o.data.vertices];a=min(vs,key=lambda v:v.y);b=max(vs,key=lambda v:v.y);z=a.z+(y-a.y)*(b.z-a.z)/(b.y-a.y)-2.8;check('roof interior eaves '+str(side),abs(z-2)<1e-5,z)
spec=json.loads((O/'windows.json').read_text())['windows']
for w in spec:
 objs=[o for o in bpy.data.collections['V08_P1'].all_objects if o.get('opening_id')==w['id']]
 jambs=[o for o in objs if '_jamb' in o.name];boxes=[bb(o) for o in jambs];low=min(b[0][2] for b in boxes);high=max(b[1][2] for b in boxes);centers=[sum((b[0][1],b[1][1]))/2 for b in boxes]
 check(w['id']+' height/sill',abs(high-low-1.6)<1e-5 and abs(low-3.15)<1e-5,dict(height=high-low,sill=low-2.8))
 check(w['id']+' alignment',max(abs(y-3.89064301882) for y in centers)<1e-5,centers)
assert 'V08_POOL_water' in bpy.data.collections['V08_P1'].all_objects
lo,hi=bb(bpy.data.objects['V08_POOL_water']);dims=[hi[i]-lo[i] for i in range(3)];check('water nominal within 2mm inset',all(abs(a-b)<.003 for a,b in zip(dims,[3,2,.72])),dims)
def inside(x,y):return 1.60319-1e-4<=x<=7.98019+1e-4 and -7.93381-1e-4<=y<=-2.53881+1e-4 and (y>=-5.13381-1e-4 or x<=5.48319+1e-4)
bad=[]
for o in bpy.data.collections['V08_P1'].all_objects:
 if not o.name.startswith('V08_POOL_') or o.type!='MESH' or any(s in o.name for s in ('leaf','light','towel')):continue
 lo,hi=bb(o)
 if not all(inside(x,y) for x in (lo[0],hi[0]) for y in (lo[1],hi[1])):bad.append(o.name)
check('pool solid envelopes inside provisional terrace L',not bad,bad)
check('superseded pool excluded from production scenes',not any(o.name in bpy.data.scenes['CP_V08_TERRACE_DUSK'].objects for o in bpy.data.collections['V08_ARCHIVE_SUPERSEDED'].objects),len(bpy.data.collections['V08_ARCHIVE_SUPERSEDED'].objects))
report=dict(checks=checks,all_passed=all(c['passed'] for c in checks),limitations=['Does not certify structural design, clearances, CAD interpretation or visual photographic quality','Window widths retained from CAD, height and sill matched to kitchen by client confirmation 2026-10-25','Ridge3m and floor levels remain working assumptions'])
(O/'verification.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
assert report['all_passed'], 'Measured geometry QA failure'
