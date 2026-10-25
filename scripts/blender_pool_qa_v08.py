"""Remove orphaned v06 pool trims; refine authored planting geometry."""
import bpy,random,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];archive=bpy.data.collections['V08_ARCHIVE_SUPERSEDED'];col=bpy.data.collections['V08_P1'];removed=[];random.seed(818)
for o in list(col.all_objects):
 if o.name.startswith('V08_D_pool_'):
  archive.objects.link(o)
  for c in list(o.users_collection):
   if c!=archive:c.objects.unlink(o)
  removed.append(o.name)
for o in list(col.objects):
 if o.name.startswith('V08_POOL_leaf') and o.type=='MESH':
  sub=o.modifiers.new('Curved leaf lamina','SUBSURF');sub.levels=2;sub.render_levels=2
  sol=o.modifiers.new('Leaf thickness','SOLIDIFY');sol.thickness=.0005
  for i in range(2):
   q=o.copy();q.data=o.data.copy();col.objects.link(q);q.location.x+=random.uniform(-.035,.035);q.location.y+=random.uniform(-.025,.025);q.location.z-=.10+i*.09
(R/'model/visual-v08/pool-qa.json').write_text(json.dumps({'orphaned_old_trims_archived':removed,'leaf_lamina':'subdivision and thickness; authored geometry'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Archived orphaned trims',len(removed))
