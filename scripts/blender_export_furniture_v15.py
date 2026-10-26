"""Background-only furniture library export, each asset in its own appendable collection."""
import bpy,json
from pathlib import Path
assert bpy.app.background
R=Path(__file__).resolve().parents[1];cat=json.loads((R/'model/visual-v15/catalog.json').read_text());s=bpy.data.scenes.new('CASA_PALMA_FURNITURE_LIBRARY_V15');keep=set();cols=[]
for asset in cat['assets']:
 c=bpy.data.collections.new('CP_ASSET_'+asset['id']);s.collection.children.link(c);cols.append(c)
 for name in asset['objects']:
  o=bpy.data.objects[name];c.objects.link(o);keep.add(o)
 c['reference']=asset['reference'];c['status']='authored visual interpretation; not a manufacturing model'
for w in bpy.context.window_manager.windows:w.scene=s
for other in list(bpy.data.scenes):
 if other!=s:bpy.data.scenes.remove(other)
for o in list(bpy.data.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):
 if c not in cols:bpy.data.collections.remove(c)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Furniture_Library_v15.blend'),compress=True);print('Furniture library exported',len(cols),'collections')
