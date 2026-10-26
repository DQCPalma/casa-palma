"""Include retained bedding and appliances in the reusable furniture assemblies."""
import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'model/visual-v15/catalog.json';cat=json.loads(p.read_text())
for a in cat['assets']:
 if a['id']=='suite_bed_headboard':
  for o in bpy.data.collections['V08_P0'].all_objects:
   if any(k in o.name for k in ('master_mattress','master_duvet','master_throw','master_pillow','master_decorative_sham')) and o.name not in a['objects']:a['objects'].append(o.name)
 if a['id']=='kitchen_island':
  for name in ('V08_N0482_P1_island','V08_N0483_P1_island'):
   if name not in a['objects']:a['objects'].append(name)
p.write_text(json.dumps(cat,indent=2));bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True);print('Retained bedding and hob included in library catalogue')
