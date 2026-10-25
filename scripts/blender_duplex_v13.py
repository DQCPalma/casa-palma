"""Integrate approved pool in presentation scenes; align kitchen sill to existing bar."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v13';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v13.blend';assert not target.exists();assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v12.blend'
bar=bpy.data.objects['V08_N0503_P1_breakfast'];z=max((bar.matrix_world@v.co).z for v in bar.data.vertices);head=4.75;old=4.15
col=bpy.data.collections['V08_P1'];obs=[o for o in col.all_objects if o.get('opening_id')=='P1_V06']
for o in obs:
 if o.type!='MESH':continue
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if 'spandrel' in o.name:
   if p.z>3:p.z+=z-old
  elif 'lintel' in o.name or 'cassette' in o.name:pass
  elif 'sill' in o.name:p.z+=z-old
  else:p.z=z+(p.z-old)*(head-z)/(head-old)
  v.co=o.matrix_world.inverted()@p
 o['sill_above_floor']=z-2.8;o['head_above_floor']=head-2.8;o['status']='client align kitchen window to existing timber bar top';o['alignment_source']=bar.name
pool=bpy.data.collections['V10_POOL_CLIENT_LAYOUT']
master=bpy.data.scenes['CP_MASTER_V08'];master.name='CP_MASTER_V13_DUPLEX'
assert all(o.name in master.objects for o in pool.all_objects)
terrace=bpy.data.scenes['CP_V08_TERRACE_DUSK']
views=[]
def cam(id,scene,pos,aim,lens):
 d=bpy.data.cameras.new('V13_CAM_'+id);o=bpy.data.objects.new(d.name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.05
 views.append(dict(id=id,room='Duplex integrado',floor='Piso1',scene=scene.name,camera=o.name,status='preview'))
cam('terrace-integrated',terrace,(7.5,-3.1,6.6),(3.6,-6.3,4.1),36)
cam('duplex-overview',master,(16,-18,15),(6,-1.7,2.8),42)
oldviews=json.loads((R/'model/visual-v08/views.json').read_text());views.append(next(v for v in oldviews if v['id']=='kitchen-a'))
(O/'views.json').write_text(json.dumps(views,indent=2))
report=dict(kitchen_opening='P1_V06',bar_top_z=z,sill_above_floor=z-2.8,window_height=head-z,head_above_floor=head-2.8,other_windows_unchanged=True,pool_objects_in_duplex=len(pool.all_objects),pool_integrated=True,master_scene=master.name,status='model alignment verified; not surveyed construction datum')
(O/'geometry.json').write_text(json.dumps(report,indent=2))
bpy.context.window.scene=terrace;terrace.camera=bpy.data.objects['V13_CAM_terrace-integrated']
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print(json.dumps(report))
