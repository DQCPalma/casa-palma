"""Matched v03/v04 views and interior/exterior evidence, test resolution only."""
import bpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04'
def render(s,file,cam=None):
    if cam:s.camera=bpy.data.objects[cam]
    s.render.filepath=str(OUT/(file+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
for f in ['P0','P1']:
    s=bpy.data.scenes['CP_V04_'+f];render(s,'v04-axon-'+f);old=s.camera
    d=bpy.data.cameras.new('V04_TOP_'+f);d.type='ORTHO';d.ortho_scale=14 if f=='P0' else 20;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(6,-.2 if f=='P0' else -1.8,25);s.camera=o;render(s,'v04-plan-'+f);s.camera=old
render(bpy.data.scenes['CP_MASTER_V04'],'v04-duplex-roof')
render(bpy.data.scenes['CP_V04_ROOF_AXON'],'v04-roof')
s=bpy.data.scenes['CP_V04_CYCLES_PILOT']
for name,cam in [('living','V04_PILOT_living'),('kitchen','V04_PILOT_kitchen'),('terrace-interior','V04_TERRACE_INTERIOR'),('terrace-exterior','V04_TERRACE_EXTERIOR'),('threshold','V04_THRESHOLD_DETAIL')]:render(s,'v04-'+name,cam)
# Same roof camera for v03, inside v04 file only. Original v03 on disk unchanged.
s=bpy.data.scenes['CP_V03_ROOF_HYPOTHESIS'];old=s.camera;src=bpy.data.scenes['CP_V04_ROOF_AXON'].camera;o=bpy.data.objects.new('V03_MATCH_V04_ROOF',src.data.copy());s.collection.objects.link(o);o.location=src.location.copy();o.rotation_euler=src.rotation_euler.copy();s.camera=o;render(s,'v03-roof-matched');s.camera=old
bpy.context.window.scene=bpy.data.scenes['CP_V04_P1'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('v04 visual evidence saved')
