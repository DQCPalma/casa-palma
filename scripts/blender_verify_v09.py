"""Measure production meshes, not just the parameter report."""
import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def bounds(o):
 p=[o.matrix_world@v.co for v in o.data.vertices]
 return [[min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]]
checks={};measure={};w=bpy.data.objects['V09_POOL_water'];lo,hi=bounds(w);measure['clear_water']=[hi[i]-lo[i] for i in range(3)]
checks['clear_water_matches_disclosed_shell']=all(abs(a-b)<1e-5 for a,b in zip(measure['clear_water'],[2.24,1.84,.719]))
for id,width in [('P1_V06',2.166),('P1_V12',1.77),('P1_V13',1.77),('P1_V07',1.565),('P1_V10',1)]:
 obs=[o for o in bpy.data.collections['V08_P1'].all_objects if o.get('opening_id')==id and ('jamb' in o.name or 'rail' in o.name)]
 bs=[bounds(o) for o in obs];bottom=min(b[0][2] for b in bs);top=max(b[1][2] for b in bs);left=min(b[0][0] for b in bs);right=max(b[1][0] for b in bs)
 measure[id]=dict(height=top-bottom,head=top-2.8,sill=bottom-2.8,width=right-left)
 checks[id]=abs(top-bottom-.6)<1e-5 and abs(top-4.75)<1e-5 and abs(right-left-width)<1e-5
solid=[o for o in bpy.data.collections['V09_POOL_CLIENT_LAYOUT'].all_objects if o.type=='MESH' and any(s in o.name for s in ['_base','_wall','_platform','_planter','_lateral'])]
checks['solid_assembly_within_client_rectangle']=all(1.60319-1e-5<=bounds(o)[0][0] and bounds(o)[1][0]<=5.48319+1e-5 and -7.93381-1e-5<=bounds(o)[0][1] and bounds(o)[1][1]<=-5.33381+1e-5 for o in solid)
checks['v08_pool_removed_from_production']=not any(o.name.startswith('V08_POOL_') for o in bpy.data.collections['V08_P1'].all_objects)
result=dict(checks=checks,measurements=measure,all_passed=all(checks.values()),limitations=['Does not validate structure, circulation, watertightness or architectural completeness'])
(R/'model/visual-v09/verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));assert result['all_passed']
