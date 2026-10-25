"""Integrated raised planting pockets; visible soil 50mm below coping."""
import bpy,bmesh,ast,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v12';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v12.blend';assert not target.exists();assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v11.blend'
added=[];col=bpy.data.collections['V10_POOL_CLIENT_LAYOUT'];archive=bpy.data.collections.new('V12_REPLACED_PLANTERS');archive.use_fake_user=True
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V12_'"))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box')],type_ignores=[]),'<helpers>','exec'))
for o in list(col.all_objects):
 if 'POOL_planter_' in o.name or 'POOL_soil_' in o.name:
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];soil=bpy.data.materials['V09_soil']
L=1.60319;X=L+3.88;B=-7.93381;F=B+2.6;Z=3.16;top=4.03;earth=top-.05
# Continuous outer envelope to the terrace's three boundary planes.
# These are visual envelope masses, not a specified solid concrete structure.
zones=[('left',(L,B),(L+.24,F)),('right',(X-.24,B),(X,F)),('rear',(L+.24,B),(X-.24,B+.20))]
for name,(x,y),(xx,yy) in zones:
 o=box('POOL_integrated_block_'+name,(x,y,Z),(xx,yy,earth-.02),stone,.002);o['status']='visual external envelope; internal build-up and root volume unresolved'
 box('POOL_soil_'+name,(x+.025,y+.025,earth-.02),(xx-.025,yy-.025,earth),soil,0)
 for a,b in [((x,y,earth-.02),(x+.025,yy,top)),((xx-.025,y,earth-.02),(xx,yy,top)),((x+.025,y,earth-.02),(xx-.025,y+.025,top)),((x+.025,yy-.025,earth-.02),(xx-.025,yy,top))]:box('POOL_planter_rim_'+name,a,b,stone,.002)
# Rescale existing side growth into shallow visible planting height, retaining dense leaves.
for o in col.all_objects:
 if 'planting_' not in o.name:continue
 rear='rear_planting' in o.name
 oldbase=4.148 if rear else 3.47;oldtop=5.66273 if rear else 4.26457;newtop=5.66 if rear else top+.20
 def zmap(z):return earth+(z-oldbase)/(oldtop-oldbase)*(newtop-earth)
 if o.type=='MESH':
  for v in o.data.vertices:v.co.z=zmap(v.co.z)
 elif o.type=='CURVE':
  for s in o.data.splines:
   for p in s.points:p.co.z=zmap(p.co.z)
 o['planting_surface_z']=earth;o['root_volume']='not represented; requires construction detail'
s=bpy.data.scenes['CP_V11_POOL_REVIEW'];s.name='CP_V12_POOL_REVIEW'
views=json.loads((R/'model/visual-v11/views.json').read_text())
for v in views:v['scene']=s.name
(O/'views.json').write_text(json.dumps(views,indent=2))
report=dict(coping_z=top,planting_surface_z=earth,visible_recess=.05,side_band=.24,rear_band=.20,rear_seating_band=.40,outer_envelope=[3.88,2.60],boundary_planes=dict(left=L,right=X,rear=B),pool_and_furniture_unchanged=True,limitations=['5cm is visible soil recess, not root depth','Envelope is visual, not structural specification','Side wall heights not inferred; block reaches terrace boundary planes'])
(O/'geometry.json').write_text(json.dumps(report,indent=2))
for o in col.all_objects:
 if o.name.startswith('V12_POOL_soil_'):assert all(abs(v.co.z-earth)<1e-5 or abs(v.co.z-(earth-.02))<1e-5 for v in o.data.vertices)
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('v12 integrated block saved; soil recess verified50mm; original pool and furniture preserved')
