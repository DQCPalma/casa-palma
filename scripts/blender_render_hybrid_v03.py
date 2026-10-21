"""Reproduce review plates and Cycles pilots in the saved master v03."""
import bpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/hybrid-v03'
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v03.blend'
for name,file in [('CP_V03_P0','hybrid-P0'),('CP_V03_P1','hybrid-P1'),('CP_MASTER_V03','hybrid-duplex'),('CP_V03_REVIEW','hybrid-review'),('CP_V03_ROOF_HYPOTHESIS','hybrid-roof')]:
    s=bpy.data.scenes[name];s.render.filepath=str(OUT/(file+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
for floor in ['P0','P1']:
    s=bpy.data.scenes['CP_V03_'+floor];old=s.camera
    d=bpy.data.cameras.new('V03_TOP_'+floor);d.type='ORTHO';d.ortho_scale=14
    c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(6,-.2 if floor=='P0' else -1.8,25);c.rotation_euler=(0,0,0);s.camera=c
    s.render.filepath=str(OUT/('hybrid-top-'+floor+'.png'));bpy.ops.render.render(write_still=True,scene=s.name);s.camera=old
# Same framing for CAD and hybrid P1, translating the CAD camera to its local coordinates.
s=bpy.data.scenes['CP_R02_P1'];old=s.camera;c=bpy.data.objects.new('CAD_V03_MATCHED',bpy.data.scenes['CP_V03_P1'].camera.data.copy());s.collection.objects.link(c);c.matrix_world=bpy.data.scenes['CP_V03_P1'].camera.matrix_world.copy();c.location-=Vector((11.907190828,1.245186972,2.8));s.camera=c
s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.filepath=str(OUT/'CAD-v02-P1.png');bpy.ops.render.render(write_still=True,scene=s.name);s.camera=old
s=bpy.data.scenes['CP_V03_CYCLES_PILOT']
for name in ['living','kitchen']:
    s.camera=bpy.data.objects['PILOT_'+name];s.render.filepath=str(OUT/('cycles-'+name+'-pilot.png'));bpy.ops.render.render(write_still=True,scene=s.name)
bpy.context.window.scene=bpy.data.scenes['CP_V03_P1'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Rendered technical plates and both Cycles pilots; saved master')
