"""v24: 120cm paving, wall lanterns, measured pool review scenes. Pool unchanged."""
import bpy,bmesh,ast,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v24';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v23.blend'
target=R/'model/blender/Casa_Palma_Master_v24.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];bpy.context.window.scene=s;bpy.context.view_layer.update()
pool=bpy.data.collections['V10_POOL_CLIENT_LAYOUT'];tree=ast.parse((R/'scripts/blender_terrace_v21.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pool_hash'],type_ignores=[]),'<hash>','exec'));before=pool_hash()
col=bpy.data.collections.new('V24_PAVING_WALL_DECOR');bpy.data.collections['V08_P1'].children.link(col);added=[]
archive=bpy.data.collections.new('V24_OLD_60CM_TILES');archive.use_fake_user=True
for o in list(s.objects):
 if o.name.startswith('V22_stone_tile'):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V24_'");tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','uv')],type_ignores=[]),'<helpers>','exec'))
paving=bpy.data.materials['V22_greige_limestone']
for i in range(6):
 for j in range(5):
  x=1.60319+i*1.2;y=-7.93381+j*1.2;X=min(x+1.197,7.98319);Y=min(y+1.197,-2.539)
  if X>x and Y>y:box('stone_tile_120',(x+.0015,y+.0015,3.1603),(X,Y,3.164),paving,.0007)
# Reuse already licensed Poliigon oak via addon. No purchase or download.
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True)
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];black=bpy.data.materials['V19_black_metal'];bronze=bpy.data.materials['V08_pool_brushed_bronze'];glass=bpy.data.materials['V22_lantern_glass'];wax=bpy.data.materials['V22_candle_wax'];led=bpy.data.materials['V21_LED2700K'];clay=bpy.data.materials['V19_warm_ceramic']
# Slim wall-mounted ledge projects 16cm from solid planter face, below soil, leaving plants intact.
box('oak_wall_ledge',(1.844,-4.96,3.63),(2.004,-2.92,3.67),wood,.007)
for y in (-4.79,-3.13):box('bronze_bracket',(1.843,y,3.49),(1.99,y+.025,3.63),bronze,.003)
# Lantern width 12cm fits ledge; explicit flat glass faces avoid warped reflections.
def lantern(y,h):
 x=1.925;z=3.67;w=.12
 for zz in (z,z+h):box('wall_lantern_frame',(x-w/2,y-w/2,zz),(x+w/2,y+w/2,zz+.012),black,.002)
 for xx in (x-w/2,x+w/2-.006):
  for yy in (y-w/2,y+w/2-.006):box('wall_lantern_post',(xx,yy,z),(xx+.006,yy+.006,z+h),black,.001)
 for xx in (x-w/2+.006,x+w/2-.008):
  o=box('wall_lantern_glass',(xx,y-w/2+.006,z+.012),(xx+.002,y+w/2-.006,z+h),glass,0)
  for p in o.data.polygons:p.use_smooth=False
 for yy in (y-w/2+.006,y+w/2-.008):
  o=box('wall_lantern_glass',(x-w/2+.006,yy,z+.012),(x+w/2-.006,yy+.002,z+h),glass,0)
  for p in o.data.polygons:p.use_smooth=False
 lathe('wall_candle',(x,y,z+.013),[(0,0),(.026,0),(.026,h*.62),(0,h*.62)],wax)
 curve('wall_wick',[(x,y,z+.013+h*.62),(x,y,z+.022+h*.62)],.001,black)
 ell('wall_flame',(x,y,z+.03+h*.62),(.004,.004,.012),led)
 curve('wall_lantern_handle',[(x,y+.04*math.cos(i*math.pi/24),z+h+.015+.05*math.sin(i*math.pi/24)) for i in range(25)],.002,black)
 d=bpy.data.lights.new('V24_candle','POINT');d.energy=.6;d.color=(1,.48,.16);d.shadow_soft_size=.015;o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(x,y,z+.04+h*.62)
lantern(-4.66,.27);lantern(-3.2,.32)
lathe('ceramic_vessel',(1.925,-3.78,3.67),[(0,0),(.035,0),(.055,.06),(.045,.12),(.022,.17),(.018,.17),(.018,.14)],clay)
lathe('bronze_small_bowl',(1.925,-4.08,3.67),[(0,0),(.025,0),(.055,.035),(.052,.039),(.02,.008),(0,.008)],bronze)
for name in added:
 o=bpy.data.objects[name]
 if o.active_material==wood:uv(o,1.4);o.data.uv_layers[-1].active_render=True
# Exact world-space bounds exported for independent audit, no inferred physical measurements.
measured={}
for o in pool.all_objects:
 if o.type=='MESH':
  lo,hi=bounds(o);measured[o.name]={'min':list(lo),'max':list(hi),'size':[hi[i]-lo[i] for i in range(3)]}
(O/'pool-measurements.json').write_text(json.dumps(measured,indent=2))
# Isolated linked pool review. Plants, cushions and rear wall retained in front/axon.
review=bpy.data.scenes.new('CP_V24_POOL_MEASURED');review.collection.children.link(pool);review.world=s.world
for o in s.objects:
 if o.type=='LIGHT' and o.data.type=='SUN':review.collection.objects.link(o)
d=bpy.data.lights.new('V24_review_fill','AREA');d.energy=550;d.shape='DISK';d.size=5;o=bpy.data.objects.new(d.name,d);review.collection.objects.link(o);o.location=(3.5,-3.8,8);o.rotation_euler=(Vector((3.5,-6.5,3.5))-o.location).to_track_quat('-Z','Y').to_euler()
views=[];annotations={}
def camera(ident,scene,pos,aim,scale=None,lens=36):
 d=bpy.data.cameras.new('V24_CAM_'+ident);o=bpy.data.objects.new(d.name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens
 if scale:d.type='ORTHO';d.ortho_scale=scale
 scene.camera=o;scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
 views.append(dict(id=ident,room=ident,floor='Terrace',scene=scene.name,camera=o.name));return o
camera('wall-decor',s,(5.0,-4.15,4.85),(1.9,-4.0,3.75),lens=32)
camera('terrace-floor',s,(6.4,-5.1,5.7),(3.7,-3.8,3.5),lens=24)
front=camera('pool-front',review,(3.54319,-.7,4.4),(3.54319,-6.6,4.4),6.4)
axon=camera('pool-axon',review,(9,-.6,8.6),(3.54319,-6.6,4.25),9.0)
# Plan scene excludes tall foliage/rear wall and furniture ONLY for dimension clarity.
plan=bpy.data.scenes.new('CP_V24_POOL_PLAN');plan.world=review.world
plan_names=[n for n in measured if n.startswith(('V09_POOL_','V10_POOL_sitting_step','V10_POOL_level_lateral_deck','V12_POOL_')) and not any(k in n for k in ['frame_fastener','underwater','skimmer'])]
for n in plan_names:plan.collection.objects.link(bpy.data.objects[n])
for o in review.objects:
 if o.type=='LIGHT':plan.collection.objects.link(o)
top=camera('pool-plan',plan,(3.54319,-6.63381,12),(3.54319,-6.63381,3.16),6.5)
bpy.context.view_layer.update()
# Dimension endpoints are true 3D coordinates; offset dimension lines lie in view planes.
def dim(ident,cam,scene,a,b,label):
 cam.matrix_world=Matrix.LocRotScale(cam.location,cam.rotation_euler.to_quaternion(),cam.scale)
 def px(p):
  v=world_to_camera_view(scene,cam,Vector(p));return [v.x*1920,(1-v.y)*1080]
 annotations.setdefault(ident,[]).append({'a':px(a),'b':px(b),'label':label})
dim('pool-plan',top,plan,(1.60319,-5.02,4.03),(5.48319,-5.02,4.03),'3,88 m — conjunto')
dim('pool-plan',top,plan,(5.78,-7.93381,4.03),(5.78,-5.33381,4.03),'2,60 m')
dim('pool-plan',top,plan,(2.92319,-6.1,4.04),(5.16319,-6.1,4.04),'2,24 m — agua livre')
dim('pool-plan',top,plan,(4.7,-7.25381,4.04),(4.7,-5.41381,4.04),'1,84 m')
dim('pool-front',front,review,(1.60319,-5.1,2.98),(5.48319,-5.1,2.98),'3,88 m — conjunto')
dim('pool-front',front,review,(5.75,-5.1,3.16),(5.75,-5.1,4.03),'0,87 m — topo')
dim('pool-front',front,review,(1.84319,-5.1,3.68),(2.84319,-5.1,3.68),'1,00 m — banco')
dim('pool-axon',axon,review,(1.60319,-5.1,3.16),(5.48319,-5.1,3.16),'3,88 m')
dim('pool-axon',axon,review,(5.7,-7.93381,3.16),(5.7,-5.33381,3.16),'2,60 m')
dim('pool-axon',axon,review,(1.4,-5.33381,3.16),(1.4,-5.33381,4.03),'0,87 m')
(O/'annotations.json').write_text(json.dumps(annotations,indent=2));(O/'views.json').write_text(json.dumps(views,indent=2))
assert pool_hash()==before
(O/'verification.json').write_text(json.dumps(dict(pool_unchanged=True,pool_before=before,pool_after=pool_hash(),tile_pitch_m=1.2,joints_m=.003,poliigon_result=list(pol),nominal_water=[2.4,2],actual_water=measured['V09_POOL_water']['size'],actual_glass=measured['V09_POOL_glass']['size'],status='measured model, not validated construction'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v24 saved, pool measured and unchanged')

