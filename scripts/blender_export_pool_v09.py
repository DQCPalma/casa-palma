"""Isolated background export; never delete contents of the live master."""
import bpy
from pathlib import Path
assert bpy.app.background
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['CP_V09_POOL_REVIEW'];keep=set(s.objects)
for w in bpy.context.window_manager.windows:w.scene=s
for other in list(bpy.data.scenes):
 if other!=s:bpy.data.scenes.remove(other)
for o in list(bpy.data.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):
 if c.name!='V09_POOL_CLIENT_LAYOUT':bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Pool_v09.blend'),compress=True)
print('Exported pool v09',len(s.objects),'objects')
