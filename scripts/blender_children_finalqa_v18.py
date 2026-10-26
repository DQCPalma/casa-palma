"""Move small toys clear of the revised cot and cap wooden rocker ends."""
import bpy
from mathutils import Vector
C=bpy.data.collections['V18_CHILDREN_REFERENCE']
for o in C.objects:
 if any(k in o.name for k in ('basket_weft','basket_warp','basket_rabbit')):o.location+=Vector((-.04,-1.09,0))
 if 'rainbow_arch' in o.name:o.location.y-=.15
 if o.type=='CURVE' and 'sheep_rocker' in o.name:o.data.use_fill_caps=True
 if any(k in o.name for k in ('picture_stem','picture_leaf')):
  if (o.type=='MESH' and min(v.co.x for v in o.data.vertices)>7) or (o.type=='CURVE' and o.data.splines[0].points[0].co.x>7):o.location.x-=.01
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.scene.camera=bpy.data.objects['V18_CAM_children-wide']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
