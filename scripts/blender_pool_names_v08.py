"""Disambiguate archived pool datablocks from production objects before water QA."""
import bpy,json
from pathlib import Path
c=bpy.data.collections['V08_P1'];changes=[]
for o in list(bpy.data.objects):
 if o.name.startswith('V08_POOL_') and o.name not in c.all_objects:
  old=o.name;o.name='ARCHIVE_'+old;changes.append([old,o.name])
for o in list(c.all_objects):
 if o.name.startswith('V08_POOL_') and '.' in o.name:
  base=o.name.rsplit('.',1)[0]
  if bpy.data.objects.get(base) is None:old=o.name;o.name=base;changes.append([old,o.name])
(Path(__file__).resolve().parents[1]/'model/visual-v08/pool-name-resolution.json').write_text(json.dumps(changes,indent=2))
print('Production names resolved',changes)
