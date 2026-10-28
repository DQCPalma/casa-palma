import bpy,ast,bmesh,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];added=[]
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V30_'").replace('wrinkles=.012*','wrinkles=.002*'))
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','curve','bounds')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];col=bpy.data.collections['V30_BUNK'];archive=bpy.data.collections['V30_ARCHIVED']
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
# Clear old wall art from the new wardrobe frontage.
for o in list(bpy.data.collections['V18_CHILDREN_REFERENCE'].objects):
 if 'picture_' in o.name:
  a,b=bounds(o)
  if a[0]>7.8:retire(o)
for o in list(bpy.data.collections['V18_CHILDREN_REFERENCE'].objects):
 if o.name.startswith(('V18_shelf_rabbit','V18_shelf_plant')):retire(o)
# Raise and centre pendant over the free room area, keeping its suspension at ceiling.
pivot=Vector((6.72,1.60,2.49));new=Vector((7.35,.32,2.49))
for o in bpy.data.collections['V18_CHILDREN_REFERENCE'].objects:
 if 'paper_' in o.name or 'pendant_cable' in o.name:o.matrix_world=Matrix.Translation(new)@Matrix.Diagonal((.8,.8,.7,1))@Matrix.Translation(-pivot)@o.matrix_world
# Keep the bed runner within the guard rather than passing through its panel.
for o in col.objects:
 if 'draped_runner' in o.name:
  for v in o.data.vertices:
   if v.co.x>6.20:v.co.x=6.20
 # Horizontal grain across the visible bunk fronts.
 if o.type=='MESH' and o.active_material==wood and o.data.uv_layers:
  for uv in o.data.uv_layers[-1].data:uv.uv=(uv.uv.y,uv.uv.x)
# Upper access through the window-side end, linked to the top step.
retire(bpy.data.objects['V30_end.001'])
box('window_end_lower',(5.205,2.122,.04),(6.255,2.15,1.30),wood,.003)
box('window_front_post',(6.222,2.122,1.30),(6.255,2.15,2.46),wood,.003)
# Upper guard higher above mattress; exact safety dimensions remain a fabrication review.
o=bpy.data.objects['V30_diamond_perforated_guard.001']
for v in o.data.vertices:v.co.z=1.21+(v.co.z-1.21)*(.505/.325)
o=bpy.data.objects['V30_guard_edge.003'];o.location.z+=.18
# Actual open-top drawer trays behind every step front, not just a painted line.
for i in range(5):
 front=6.565-i*.265;h=(i+1)*.267
 # replace the solid upper drawer volume with a low structural base and side cheeks
 name='V30_drawer_step_carcass'+('' if i==0 else f'.{i:03d}')
 retire(bpy.data.objects[name]);bottom=max(.04,h-.245)
 if bottom>.04:box('stair_lower_structure',(front-.265,2.155,.035),(front,2.735,bottom),wood,.002)
 for yy in (2.155,2.719):box('stair_cheek',(front-.265,yy,bottom),(front,yy+.016,h-.023),wood,.002)
 box('drawer_tray_bottom',(front-.235,2.188,bottom+.016),(front-.006,2.702,bottom+.028),wood,.001)
 for yy in (2.188,2.690):box('drawer_tray_side',(front-.235,yy,bottom+.028),(front-.006,yy+.012,h-.048),wood,.001)
 box('drawer_tray_back',(front-.235,2.188,bottom+.028),(front-.223,2.702,h-.048),wood,.001)
# Broader camera framing, preserving all room geometry.
for name,pos,target,lens in [('bunk',(7.9,.54,1.30),(5.80,1.42,1.24),14),('wardrobe',(6.63,1.13,1.31),(8.24,.15,1.25),14),('hall',(8.90,-1.99,1.35),(9.87,.18,1.25),17)]:
 c=bpy.data.objects['V30_CAM_'+name];c.location=pos;c.rotation_euler=(Vector(target)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
for name in added:
 o=bpy.data.objects[name]
 if o.type=='MESH':
  for p in o.data.polygons:p.use_smooth=False
  layer=o.data.uv_layers.new(name='MetricUV')
  for p in o.data.polygons:
   axis=max(range(3),key=lambda i:abs(p.normal[i]));axes=[i for i in range(3) if i!=axis]
   for li in p.loop_indices:
    v=o.data.vertices[o.data.loops[li].vertex_index].co;layer.data[li].uv=(v[axes[1]]/1.4,v[axes[0]]/1.4)
  layer.active_render=True
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v30.blend'),compress=True)

