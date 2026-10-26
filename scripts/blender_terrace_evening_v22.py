"""Independent evening lighting review, linked unchanged geometry."""
import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v22'
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];e=s.copy();e.name='CP_V22_TERRACE_EVENING'
cache={}
def obj(o):
 if o.type!='LIGHT':return o
 if o.name in cache:return cache[o.name]
 n=o.copy();n.data=o.data.copy();n.name='V22_EVENING_'+o.name
 if n.data.type=='SUN':n.data.energy=.08
 cache[o.name]=n;return n
def clone(c):
 n=bpy.data.collections.new('V22_EVENING_'+c.name)
 for o in c.objects:n.objects.link(obj(o))
 for child in c.children:n.children.link(clone(child))
 return n
for c in list(e.collection.children):e.collection.children.unlink(c);e.collection.children.link(clone(c))
for o in list(e.collection.objects):
 if o.type=='LIGHT':e.collection.objects.unlink(o);e.collection.objects.link(obj(o))
e.world=s.world.copy();e.world.name='V22_evening_world'
for n in e.world.node_tree.nodes:
 if n.type=='BACKGROUND':
  for link in list(n.inputs['Strength'].links):e.world.node_tree.links.remove(link)
  n.inputs['Strength'].default_value=.06
views=json.loads((O/'views.json').read_text())
for ident in ('terrace-new','shelf-lantern'):
 v=next(x for x in views if x['id']==ident).copy();v['id']=ident+'-evening';v['scene']=e.name;views.append(v)
(O/'views.json').write_text(json.dumps(views,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)

