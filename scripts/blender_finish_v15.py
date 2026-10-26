"""Fix mirror face clearance, remove obsolete monitor, export verification."""
import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v15'
for floor in ('P0','P1'):
 c=bpy.data.collections['V08_'+floor]
 for o in c.all_objects:
  if o.name.startswith('V15_mirror_panel'):
   a=o.get('assembly');back=next(q for q in c.all_objects if q.get('assembly')==a and q.name.startswith('V15_mirror_back'));ys=[v.co.y for v in back.data.vertices];front=-1 if '0188' in a else 1;vys=[v.co.y for v in o.data.vertices];shift=(max(ys)+.001-min(vys)) if front==1 else (min(ys)-.001-max(vys))
   for v in o.data.vertices:v.co.y+=shift
archive=bpy.data.collections['V15_REPLACED_FURNITURE']
for name in ('V08_N0432_P1_office','V08_N0433_P1_office'):
 o=bpy.data.objects[name]
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
cat=json.loads((O/'catalog.json').read_text());result={}
for asset in cat['assets']:
 obs=[bpy.data.objects[n] for n in asset['objects']];ps=[o.matrix_world@Vector(p) for o in obs for p in o.bound_box]
 lo=[min(p[i] for p in ps) for i in range(3)];hi=[max(p[i] for p in ps) for i in range(3)];result[asset['id']]=dict(objects=len(obs),bounds=[lo,hi],size=[hi[i]-lo[i] for i in range(3)])
a=result['sideboard_5.015']['size'];b=result['sideboard_7.015']['size'];assert all(abs(x-y)<1e-5 for x,y in zip(a,b))
vs=[o.matrix_world@v.co for o in bpy.data.collections['V08_P1'].all_objects if o.get('opening_id')=='P1_V10' and 'jamb' in o.name for v in o.data.vertices];assert abs(min(v.z for v in vs)-2.8)<1e-5
(O/'verification.json').write_text(json.dumps(dict(assemblies=result,matching_sideboards=True,stair_window_floor_level=True,limitations=['Bounding envelopes are not a full circulation or collision certification','Photos are design references, not dimensional/manufacturer specifications']),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True);print('Verified',len(result),'assemblies; sideboards identical size; stair window starts at floor')
