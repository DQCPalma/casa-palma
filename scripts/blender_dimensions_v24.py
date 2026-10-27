import bpy,json
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v24';annotations={}
review=bpy.data.scenes['CP_V24_POOL_MEASURED'];plan=bpy.data.scenes['CP_V24_POOL_PLAN']
front=bpy.data.objects['V24_CAM_pool-front'];axon=bpy.data.objects['V24_CAM_pool-axon'];top=bpy.data.objects['V24_CAM_pool-plan']
for cam in [front,axon,top]:cam.matrix_world=Matrix.LocRotScale(cam.location,cam.rotation_euler.to_quaternion(),cam.scale)
p=(R/'scripts/blender_terrace_v24.py').read_text(encoding='utf-8-sig');start=p.index('def dim(');end=p.index("(O/'annotations.json')")
exec(p[start:end])
(O/'annotations.json').write_text(json.dumps(annotations,indent=2))
print(annotations)
