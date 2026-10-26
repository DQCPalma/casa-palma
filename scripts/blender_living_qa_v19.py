import bpy,math
from mathutils import Vector
from pathlib import Path
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v19.blend'
s=bpy.data.scenes['CP_V08_P1'];bpy.context.window.scene=s;bpy.context.view_layer.update()
archive=bpy.data.collections['V19_REPLACED_FURNITURE']
for o in list(s.objects):
 if 'sewn_V07_D_chaise' in o.name or o.name.startswith('V08_seat_boxing'):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
col=bpy.data.collections['V19_LIVING_KITCHEN']
if not col.get('qa_done'):
 for o in col.objects:
  bb=[o.matrix_world@Vector(c) for c in o.bound_box];cx=sum(p.x for p in bb)/8
  if o.name.startswith('V19_coffee_') or (o.name.startswith('V19_book_') and cx>8):o.location+=Vector((.08,.17,0))
  if o.name.startswith('V19_chair_') and cx>8:o.location.y+=.55
 bpy.data.objects['V19_coffee_oval_top'].scale.y=.60
 o=bpy.data.objects['V19_sofa_throw']
 for v in o.data.vertices:
  x,y=v.co.x,v.co.y
  if y<2.20:z=3.39
  elif y<2.28:z=3.39+.20*(1-math.cos(math.pi*(y-2.20)/.08))/2
  elif y<2.40:z=3.59
  else:z=3.59-.44*(1-math.cos(math.pi*(y-2.40)/.11))/2
  v.co.z=z+.005*math.sin((x-7.18)*55+y*9)
 for p in o.data.polygons:p.use_smooth=True
 o.modifiers.new('Fabric thickness','SOLIDIFY').thickness=.002
 col['qa_done']=True
bpy.context.view_layer.update()
for o in s.objects:
 if o.type=='MESH' and not o.name.startswith('V19_'):
  bb=[o.matrix_world@Vector(c) for c in o.bound_box]
  if min(p.x for p in bb)<5.5 and max(p.x for p in bb)>5.2 and min(p.y for p in bb)<1.5 and max(p.y for p in bb)>1.2 and 3.55<min(p.z for p in bb)<3.8:print('Dining overlap candidate',o.name)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
# Remove the inherited vase intersecting the new central bowl.
o=bpy.data.objects.get('V08_N0660_P1_styling_177')
if o:
 for c in list(o.users_collection):c.objects.unlink(o)
 if o.name not in archive.objects:archive.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
# Mount relief against the verified solid east CAD wall, away from terrace glazing.
from mathutils import Matrix
if not col.get('art_mounted'):
 M=Matrix.Translation((10.955,1.10,4.55))@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation((-6.85,2.025,-3.93))
 for o in col.objects:
  if o.name.startswith('V19_art_'):o.matrix_world=M@o.matrix_world
 col['art_mounted']=True
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
