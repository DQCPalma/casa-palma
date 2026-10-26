"""Keep cot inside the inherited verified furniture envelope, off east wall."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];C=bpy.data.collections['V18_CHILDREN_REFERENCE']
def shift(o,delta):
 o.location+=Vector(delta)
for o in C.objects:
 if o.name.startswith('V18_cot_'):shift(o,(-.26,-.57,0))
 if any(k in o.name for k in ('right_shelf','right_plant','right_rabbit','picture_frame_right','picture_paper_right')):shift(o,(-.17,0,0))
# Correct right-hand relief motifs along with their picture, identified spatially.
for o in C.objects:
 if any(k in o.name for k in ('picture_stem','picture_leaf')):
  if o.type=='MESH' and min(v.co.x for v in o.data.vertices)>7:shift(o,(-.17,0,0))
  if o.type=='CURVE' and o.data.splines[0].points[0].co.x>7:shift(o,(-.17,0,0))
s=bpy.data.scenes['CP_V08_P0'];d=bpy.data.cameras.new('V18_CAM_children-toys');o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(6.63,-.05,1.50);o.rotation_euler=(Vector((7.25,.95,.22))-o.location).to_track_quat('-Z','Y').to_euler();d.lens=23
p=R/'model/visual-v18/views.json';v=json.loads(p.read_text(encoding='utf-8'));v.append(dict(id='children-toys',room='Brinquedos e puffs',scene=s.name,camera=o.name,floor='P0'));p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.context.view_layer.update()
ps=[o.matrix_world@Vector(p) for o in C.objects if o.name.startswith('V18_cot_') for p in o.bound_box]
assert max(p.x for p in ps)<7.84
assert min(p.y for p in ps)>.96
assert max(p.y for p in ps)<2.37
(R/'model/visual-v18/verification.json').write_text(json.dumps({'cot_bounds':[[f(p[i] for p in ps) for i in range(3)] for f in (min,max)],'cot_to_bed_nominal_gap_m':.77,'architecture_changed':False,'full_circulation_validation':False,'cot_wall_penetration_corrected_after_preview':True},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
