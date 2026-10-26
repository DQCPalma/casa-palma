"""Remove duvet/throw intersections and correct textile scale after preview QA."""
import bpy,math,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
col=bpy.data.collections['V17_SUITE_REFERENCE']
for v in bpy.data.objects['V17_blanket'].data.vertices:
 x,y,z=v.co;edge=min(y-.82,2.50-y)
 if .82<=y<=2.50:
  v.co.z=.57-.19*math.exp(-max(0,edge)/.035)-.19*math.exp(-(3.75-x)/.045)+.012*math.sin(x*29+y*6)+.006*math.sin(y*41+x*11)+.018+.002*math.sin(x*70+y*9)
 else:v.co.z=.395-.17*min(1,abs(y-(.82 if y<.82 else 2.50))/.13)
for o in col.objects:
 if o.type=='MESH' and any(k in o.name for k in ('blanket','taupe_pillow','lumbar_pillow')):
  for uv in o.data.uv_layers.active.data:uv.uv*=5.6
 if o.type=='MESH' and any(k in o.name for k in ('sleep_pillow','taupe_pillow')):
  for v in o.data.vertices:v.co.x+=(.72-v.co.z)*.20
  for mod in o.modifiers:
   if mod.type=='SUBSURF':mod.levels=2
# Broader daylight and reduced overhead fill give a less flat room.
bpy.data.objects['V08_master'].data.energy=20
bpy.data.objects['V08_window_master'].data.energy=220
# Record non-final status and exact envelopes.
from mathutils import Vector
bpy.context.view_layer.update()
groups={}
for label,key in [('bed','bed_base'),('bench','bench_'),('dresser','dresser_'),('armchair','chair_'),('nightstands','nightstand_'),('rug','rug_'),('art','art_')]:
 ps=[o.matrix_world@Vector(v) for o in col.objects if key in o.name for v in o.bound_box]
 groups[label]={'min':[min(p[i] for p in ps) for i in range(3)],'max':[max(p[i] for p in ps) for i in range(3)]}
(R/'model/visual-v17/verification.json').write_text(json.dumps({'groups':groups,'bench_to_dresser_m':.56,'limitations':['56cm nominal pinch point: circulation is not approved','Photographic architecture not copied; CAD openings and wardrobe preserved','Furniture geometry is an interpretation, not manufacturer drawings','Textures external Poliigon library; no raw asset redistribution']},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
