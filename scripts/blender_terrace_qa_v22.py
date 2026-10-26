import bpy,random
from mathutils import Vector,Matrix
from pathlib import Path
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v22.blend'
col=bpy.data.collections['V22_TERRACE_SUNLOUNGE'];random.seed(221)
# Flat pane normals: smooth cube normals bend glass optically like a lens.
for o in col.objects:
 if o.name.startswith('V22_glass_pane'):
  for p in o.data.polygons:p.use_smooth=False
if not col.get('plant_refined'):
 bark=bpy.data.materials.new('V22_branch_bark');bark.use_nodes=True;p=next(n for n in bark.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(.07,.045,.023,1);p.inputs['Roughness'].default_value=.8
 for o in list(col.objects):
  if o.name.startswith('V22_plant_stem'):o.data.materials[0]=bark
  if o.name.startswith('V22_plant_leaf'):
   center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
   for v in o.data.vertices:v.co=center+(v.co-center)*1.45
   for j in range(2):
    n=o.copy();n.data=o.data;col.objects.link(n);n.matrix_world=Matrix.Translation(center+Vector((random.uniform(-.025,.025),random.uniform(-.04,.04),random.uniform(-.025,.025))))@Matrix.Rotation(random.uniform(-1,1),4,'Z')@Matrix.Translation(-center)
 col['plant_refined']=True
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
