"""Keep piping attached after the pillow inclination adjustment."""
import bpy
for o in bpy.data.collections['V17_SUITE_REFERENCE'].objects:
 if o.type=='CURVE' and '_welt' in o.name and any(k in o.name for k in ('sleep_pillow','taupe_pillow')):
  for s in o.data.splines:
   for p in s.points:p.co.x+=(.72-p.co.z)*.20
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
