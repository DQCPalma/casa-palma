"""Preview-driven corrections: shelf/window clearance, textile collisions, camera."""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];col=bpy.data.collections['V18_CHILDREN_REFERENCE'];added=[]
src=(R/'scripts/blender_children_v18.py').read_text();tree=ast.parse(src)
# Reuse only pure modelling helper definitions, never rerun the build.
base=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V18_'");bt=ast.parse(base)
exec(compile(ast.Module(body=[n for n in bt.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe')],type_ignores=[]),'<helpers>','exec'))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','beam','uv')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];ivory=bpy.data.materials['V17_ivory_cotton'];paper=bpy.data.materials['V18_warm_paper'];ink=bpy.data.materials['V18_dark_thread'];rattan=bpy.data.materials['V18_natural_rattan']
for n in ('V08_N0156_P0_artwork_177','V08_N0157_P0_artwork_177'):
 o=bpy.data.objects[n]
 for c in list(o.users_collection):c.objects.unlink(o)
 bpy.data.collections['V18_REPLACED_CHILDREN'].objects.link(o)
# No ledges mounted across glazing: move complete book shelf assemblies onto left wall.
for o in col.objects:
 if any(k in o.name for k in ('book_ledge','shelf_book','shelf_rabbit')):
  if o.type=='MESH':
   for v in o.data.vertices:x,y,z=v.co;v.co=(5.20+3.05-y,2.43+x-5.65,z)
for o in col.objects:
 if 'accent_pillow' in o.name:
  if o.type=='MESH':
   for v in o.data.vertices:v.co.y-=.27
  elif o.type=='CURVE':
   for s in o.data.splines:
    for p in s.points:p.co.y-=.27
o=bpy.data.objects['V18_terracotta_throw']
for v in o.data.vertices:
 x,y,z=v.co;edge=min(x-5.30,6.32-x,y-.28)
 v.co.z=.44-.18*math.exp(-max(0,edge)/.035)+.008*math.sin(y*31+x*8)+.004*math.sin(x*55+y*7)+.016+.002*math.sin(x*47+y*19)
o.modifiers.new('Woven thickness','SOLIDIFY').thickness=.003
# Complete the crown of the knitted puff.
for j in range(17):
 r=.16-j*.009;z=.18+.17*math.sqrt(max(0,1-(r/.27)**2))
 curve('puff_top_knit',[(5.62+r*math.cos(i*math.tau/150),.02+r*math.sin(i*math.tau/150),z+.002*math.sin(i*1.8)) for i in range(151)],.005,rattan)
# Mushroom bedside lamp, tucked behind bed without moving the CAD wall.
lathe('bedside_table',(5.80,2.66,0),[(0,0),(.16,0),(.16,.33),(.19,.33),(.19,.36),(0,.36)],wood)
lathe('mushroom_lamp',(5.80,2.66,.36),[(0,0),(.055,0),(.055,.15),(.13,.15),(.13,.17),(.12,.21),(.09,.245),(.04,.265),(0,.27)],paper)
# Pull-along elephant toy near the window, formed geometry rather than image plane.
ell('elephant_body',(6.91,2.72,.17),(.13,.055,.085),wood);ell('elephant_head',(6.78,2.72,.205),(.065,.055,.065),wood)
for yy in (2.665,2.775):ell('elephant_ear',(6.82,yy,.205),(.045,.012,.055),wood)
curve('elephant_trunk',[(6.73,2.72,.20),(6.70,2.72,.16),(6.69,2.72,.12),(6.66,2.72,.12),(6.65,2.72,.15)],.016,wood)
for xx in (6.82,7.00):
 for yy in (2.67,2.77):ell('elephant_wheel',(xx,yy,.07),(.035,.012,.035),wood)
ell('elephant_eye',(6.755,2.666,.22),(.004,.003,.004),ink)
# Slightly more frontal composition includes floor toys and the overhead paper globe.
o=bpy.data.objects['V18_CAM_children-wide'];o.location=(6.85,-.08,1.38);o.rotation_euler=(Vector((6.72,1.65,1.12))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=14
for n in added:uv(bpy.data.objects[n],1.4)
# Make paper shade transmit light without altering the room shell.
p=next(n for n in paper.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Subsurface Weight'].default_value=.08
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Shelves clear window, textiles separated, toy elephant and lamp added')
