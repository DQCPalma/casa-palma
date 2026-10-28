import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v33'
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
for o in bpy.data.objects:
 if o.name.startswith('V33_kitchen_end_upper') and o.type=='MESH':
  for p in o.data.polygons:p.use_smooth=False
for o in bpy.context.scene.objects:
 if not o.name.startswith('V22_'):continue
 if o.type in ('MESH','CURVE'):
  p=[o.matrix_world@Vector(c) for c in o.bound_box];c=sum(p,Vector())/8
 else:c=o.location
 if abs(c.x-5.57)<.2 and abs(c.y+4.93)<.2 and 3.15<c.z<3.8:o.matrix_world=Matrix.Translation((.07,0,0))@o.matrix_world
views=json.loads((O/'views.json').read_text(encoding='utf-8-sig'))
for id,pos,target,lens in [('stools',(4.5,1.8,4.15),(3,3.5,3.6),25),('terrace',(5.1,-6.5,4.7),(5.65,-4.75,3.55),30)]:
 name='V33_CAM_'+id;d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens
 for v in views:
  if v['id']==id:v['camera']=name
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v33.blend'),compress=True)
