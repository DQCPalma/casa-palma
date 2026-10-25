"""Preview corrections: visible chaise upholstery, organic planting, full wall framing."""
import bpy,math,random
from mathutils import Vector
random.seed(1011)
c=bpy.data.collections['V10_POOL_CLIENT_LAYOUT']
assert not c.get('preview_refined')
for o in c.all_objects:
 if o.name.startswith('V10_POOL_chaise_right_back'):
  for v in o.data.vertices:v.co.z=-v.co.z
 if o.type=='MESH' and 'planting_foliage' in o.name:
  # Each authored leaf has 21 vertices; de-align the whorls to avoid horizontal rows.
  verts=list(o.data.vertices)
  for start in range(0,len(verts),21):
   shift=random.uniform(-.055,.035);angle=random.uniform(-.7,.7);pivot=o.data.vertices[start].co.copy()
   for v in verts[start:start+21]:
    p=v.co-pivot;v.co.x=pivot.x+math.cos(angle)*p.x-math.sin(angle)*p.y;v.co.y=pivot.y+math.sin(angle)*p.x+math.cos(angle)*p.y;v.co.z+=shift
  o.data.update()
o=bpy.data.objects['V09_CAM_pool-front'];o.location=(6.1,-.6,6.1);o.rotation_euler=(Vector((3.55,-6.6,4.32))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=45
c['preview_refined']=True
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Upholstery facing fixed; foliage de-aligned; complete rear wall camera')
