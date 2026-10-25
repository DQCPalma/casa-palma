"""Standalone native Blender pool asset, built only from production geometry."""
import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
assert bpy.app.background, 'Run isolated background Blender: source master remains untouched'
s=bpy.data.scenes.new('CP_POOL_REFERENCE_V08');c=bpy.data.collections.new('CP_POOL_REFERENCE_V08');s.collection.children.link(c)
for o in bpy.data.collections['V08_P1'].all_objects:
 if o.name.startswith('V08_POOL_'):c.objects.link(o)
source=bpy.data.scenes['CP_V08_TERRACE_DUSK'];s.world=source.world
for o in source.objects:
 if o.name in ('V08_CAM_pool-reference','V08_pool_sun'):s.collection.objects.link(o)
s.camera=bpy.data.objects['V08_CAM_pool-reference'];s.render.engine='CYCLES';s.cycles.samples=128;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s['status']='Visual reference adaptation; not structural or construction design';s['water_nominal_m']='3 x 2 x .72';s['client_reference']='assets/pool/reference/projecto piscina.png'
p=R/'model/blender/Casa_Palma_Pool_Reference_v08.blend'
keep=set(s.objects)
for window in bpy.context.window_manager.windows:window.scene=s
for old in list(bpy.data.scenes):
 if old!=s:bpy.data.scenes.remove(old)
for old in list(bpy.data.objects):
 if old not in keep:bpy.data.objects.remove(old,do_unlink=True)
for old in list(bpy.data.collections):
 if old!=c:bpy.data.collections.remove(old)
bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
print('Standalone pool asset exported',str(p),'objects',len(c.objects))
