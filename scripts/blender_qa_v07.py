"""Corrections discovered in contact-sheet QA; preserve exact v06 door material."""
import bpy,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v07'
with bpy.data.libraries.load(str(R/'model/blender/Casa_Palma_Master_v06.blend'),link=False) as (src,dst):
 dst.materials=['V06_R02_door_leaf']
restored=dst.materials[0];bad=bpy.data.materials['V07_R02_door_leaf'];bad.user_remap(restored);bad.name='REJECTED_V07_door_material';restored.name='V07_R02_door_leaf';restored['source']='Exact v06 material restored after name-filter QA'
for o in bpy.data.objects:
 if o.name.startswith('V07_window') and o.type=='LIGHT':
  o.visible_camera=False;o.visible_glossy=False;o.visible_transmission=False
# Contact-sheet QA: a book must fit completely on the table rather than overhang.
for o in bpy.data.objects:
 if o.name.startswith('V07_bedside_reading'):o.location.y+=.08
protected=json.loads((O/'geometry-check.json').read_text())['unchanged_protected_meshes']
for name,sha in protected.items():
 o=bpy.data.objects[name];new=hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],list(map(tuple,o.matrix_world)))).encode()).hexdigest();assert new==sha,name
(O/'qa-corrections.json').write_text(json.dumps({'door_material_restored_from_v06':True,'window_fill_camera_glossy_transmission_visibility':False,'protected_meshes_unchanged':len(protected),'final_approved':False},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath);print('QA corrections saved; protected meshes verified')
