import bpy
from mathutils import Vector,Matrix
from pathlib import Path
R=Path(__file__).resolve().parents[1]
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
for o in bpy.context.scene.objects:
 if not o.name.startswith('V22_'):continue
 if o.type in ('MESH','CURVE'):
  p=[o.matrix_world@Vector(c) for c in o.bound_box];c=sum(p,Vector())/8
 else:c=o.location
 if abs(c.x-5.64)<.2 and abs(c.y+4.93)<.2 and 3.15<c.z<3.8:o.matrix_world=Matrix.Translation((-.2,.89,0))@o.matrix_world
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v33.blend'),compress=True)
