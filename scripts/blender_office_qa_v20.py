import bpy,math,json,ast
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v20.blend'
col=bpy.data.collections['V20_OFFICE_AND_CORRECTIONS']
# Leaf meshes were authored in world coordinates: rotate around their own centroid.
for o in col.objects:
 if o.name.startswith('V20_leaf') and not o.get('rotation_corrected'):
  center=sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices);M=o.rotation_euler.to_matrix()
  for v in o.data.vertices:v.co=center+M@(v.co-center)
  o.rotation_euler=(0,0,0);o['rotation_corrected']=True
# Physical chenille scale, not the wood veneer mapping interval.
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='uv'],type_ignores=[]),'<uv>','exec'))
for o in col.objects:
 if o.name.startswith('V20_task_'):uv(o,.25)
# Ceiling regression guard after use of the material addon.
for o in bpy.data.scenes['CP_V08_P1'].objects:
 if 'ROOF_SLOPE' in o.name:assert all(m.name=='V20_ceiling_white' for m in o.data.materials)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)

for o in col.objects:
 if o.name.startswith('V20_task_') and o.type=='MESH':o.data.uv_layers[-1].active_render=True
 if o.name.startswith(('V20_leaf','V20_twig')) and not o.get('shelf_clearance_fixed'):
  if o.type=='MESH':pts=[v.co for v in o.data.vertices]
  else:pts=[p.co for s in o.data.splines for p in s.points]
  if pts and max(p.z for p in pts)<4.25:
   for p in pts:p.z=3.69+(p.z-3.69)*.45
  o['shelf_clearance_fixed']=True
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)

