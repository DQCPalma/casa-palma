"""Presentation cameras and removal of inherited planter intersecting sideboard."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v15';archive=bpy.data.collections['V15_REPLACED_FURNITURE']
for o in list(bpy.data.collections['V08_P1'].all_objects):
 if 'P1_plant_458' in o.name:
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
s=bpy.data.scenes['CP_V08_P1'];c=bpy.data.objects.get('V15_CAM_sideboards')
if c is None:
 d=bpy.data.cameras.new('V15_CAM_sideboards');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(6,1.5,4.6);c.rotation_euler=(Vector((6,3.55,3.35))-c.location).to_track_quat('-Z','Y').to_euler();d.lens=24
v=json.loads((O/'views.json').read_text());existing={q['id'] for q in v}
for q in [dict(id='sideboards',room='Aparadores iguais',floor='Piso1',scene=s.name,camera=c.name),dict(id='stair-window',room='Janela das escadas',floor='Piso1',scene=s.name,camera='V14_CAM_facade')]:
 if q['id'] not in existing:v.append(q)
(O/'views.json').write_text(json.dumps(v,indent=2));bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Inherited planter collision removed; presentation views ready')
