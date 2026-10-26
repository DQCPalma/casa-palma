"""Visual QA fixes and geometric capsule cutouts for Montessori panels."""
import bpy,bmesh,ast,math,json,random
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v15';added=[]
col=bpy.data.collections['V08_P0'];archive=bpy.data.collections['V15_REPLACED_FURNITURE']
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
for o in list(col.all_objects):
 if 'child_pillow' in o.name or o.name.startswith(('V15_toddler_slotted','V15_toddler_rail','V15_toddler_end_')):retire(o)
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V15_'"))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['V15_birch_visual']
def panel_tile(name,cx,cy,axis,w=.11):
 # Ring between rectangle and capsule opening, extruded through 22mm plywood.
 angles=sorted(set([i*math.tau/40 for i in range(40)]+[math.atan2(sz*.245,sx*w/2)%math.tau for sx in (-1,1) for sz in (-1,1)]))
 inner=[];outer=[]
 for a in angles:
  ca,sa=math.cos(a),math.sin(a);r=min((w/2)/max(abs(ca),1e-9),.245/max(abs(sa),1e-9));outer.append((r*ca,r*sa));inner.append((.028*ca,.165*(1 if sa>=0 else -1)+.028*sa))
 verts=[];n=len(angles)
 for dep in (0,.022):
  for ring in (outer,inner):
   for u,z in ring:verts.append((cx+dep,cy+u,.365+z) if axis=='y' else (cx+u,cy+dep,.365+z))
 faces=[]
 for i in range(n):
  j=(i+1)%n;faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
 o=mesh(name,verts,faces,wood);o['assembly']='montessori_bed';o['status']='visual reference interpretation, not product safety certification'
 for p in o.data.polygons:p.use_smooth=False
 be=o.modifiers.new('Rounded plywood edges','BEVEL');be.width=.002;be.segments=3
for xx in (5.55,6.468):
 for i in range(18):
  if xx>6 and i<5:continue
  panel_tile('montessori_capsule_side',xx,.455+i*.11,'y')
for yy in (.40,2.425):
 for i in range(8):panel_tile('montessori_capsule_end',5.60875+i*.1175,yy,'x',.1175)
# Add small outside book pocket, on solid side clear of the access opening.
box('montessori_book_pocket',(6.49,1.30,.20),(6.56,1.69,.40),wood,.008)
for o in [bpy.data.objects[n] for n in added]:o['assembly']='montessori_bed'
# Reference sideboards use dark-stained timber, distinct from other walnut furniture.
m=bpy.data.materials['V15_dark_timber']
for n in m.node_tree.nodes:
 if n.type=='VALTORGB':n.color_ramp.elements[0].color=(.018,.008,.004,1);n.color_ramp.elements[1].color=(.085,.035,.015,1)
# Denser authored shag loops via shared curve instances.
col=bpy.data.collections['V08_P1'];pile=bpy.data.objects['V15_rug_pile'];pile.data.bevel_depth=.003
for i in range(9):
 o=pile.copy();o.data=pile.data;col.objects.link(o);o.location.x=(i%3-1)*.012;o.location.y=(i//3-1)*.012;o['assembly']='living_rug';added.append(o.name)
views=json.loads((O/'views.json').read_text());old=json.loads((R/'model/visual-v08/views.json').read_text())
for v in old:
 if v['id'] in ('wc-master-a','wc-child-a'):views.append(v)
(O/'views.json').write_text(json.dumps(views,indent=2))
cat=json.loads((O/'catalog.json').read_text())
for asset in cat['assets']:
 asset['objects']=[o.name for floor in ('P0','P1') for o in bpy.data.collections['V08_'+floor].all_objects if o.get('assembly')==asset['id']]
(O/'catalog.json').write_text(json.dumps(cat,indent=2));bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Floating pillow removed, real rounded slots, dark sideboards, denser rug; WC views added')
