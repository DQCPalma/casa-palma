"""Repair return-wall top after client alignment and remove unsupported inherited props."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];y0=-2.03835578;y1=3.81564301882;ym=(y0+y1)/2
for name in ('V08_CAD_P1_W06','V08_CAD_P1_W08'):
 o=bpy.data.objects[name]
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if p.z>4.4:p.z=5.8-abs(p.y-ym)/((y1-y0)/2);v.co=o.matrix_world.inverted()@p
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
archive=bpy.data.collections['V08_ARCHIVE_SUPERSEDED']
for name in ('V08_N0652_P1_styling_176','V08_N0653_P1_styling_176'):
 o=bpy.data.objects[name]
 if o.name not in archive.objects:archive.objects.link(o)
 for c in list(o.users_collection):
  if c!=archive:c.objects.unlink(o)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Return junctions repaired; two unsupported inherited props archived')
