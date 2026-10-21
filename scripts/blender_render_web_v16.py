"""Render imported source and export an interoperable GLB; legacy sources untouched."""
import bpy,math,contextlib,io
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/web-v16'
for f in ['0','1']:
    s=bpy.data.scenes['WEB_V16_PISO_'+f];s.render.engine='BLENDER_EEVEE'
    s.render.filepath=str(OUT/('blender-P'+f+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
s=bpy.data.scenes['WEB_V16_COMPLETE'];s.render.engine='BLENDER_EEVEE'
for v in ['living','kitchen','parents','terrace']:
    s.camera=bpy.data.objects['WEB_VIEW_'+v];s.render.filepath=str(OUT/('blender-'+v+'.png'));bpy.ops.render.render(write_still=True,scene=s.name)
s=bpy.data.scenes['WEB_V16_PISO_1'];cam=s.camera
cam.data.type='PERSP';cam.data.lens=22
cam.location=(5+math.sin(.8)*18*math.cos(.95),-(5+math.cos(.8)*18*math.cos(.95)),3+math.sin(.95)*18)
cam.rotation_euler=(Vector((5,-5,3))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath=str(OUT/'blender-P1-matched.png');bpy.ops.render.render(write_still=True,scene=s.name)
bpy.context.window.scene=bpy.data.scenes['WEB_V16_COMPLETE']
log=io.StringIO()
with contextlib.redirect_stdout(log):bpy.ops.export_scene.gltf(filepath=str(OUT/'Casa_Palma_Web_v16.glb'),export_format='GLB',use_active_scene=True,export_apply=False)
(OUT/'gltf-export.log').write_text(log.getvalue(),encoding='utf-8')
bpy.context.window.scene=bpy.data.scenes['WEB_V16_PISO_1']
assert Path(bpy.data.filepath).name=='Casa_Palma_Web_v16_Imported.blend'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
