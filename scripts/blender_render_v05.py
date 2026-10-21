"""Render actual v05 geometry with Cycles GPU; no image generation."""
import bpy,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/interiors-v05'
s=bpy.data.scenes['CP_V05_CYCLES_PILOT']
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
for name in ['living','kitchen','terrace']:
 s.camera=bpy.data.objects['V05_'+name];s.render.filepath=str(OUT/('v05-'+name+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
s.camera=bpy.data.objects['V05_living'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Three Cycles 1600x900 pilots rendered')
