import bpy,bmesh,ast,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v31';O.mkdir(exist_ok=True);added=[]
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v30.blend'
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V31_'"));exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','mat','bounds')],type_ignores=[]),'<helpers>','exec'))
white=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];black=mat('black_handles',(.012,.012,.012),.35,.3)
archive=bpy.data.collections.new('V31_ARCHIVED');archive.use_fake_user=True
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True))
for o in list(bpy.data.collections['V29_KITCHEN_TOP_STORAGE'].objects):retire(o)
for o in list(bpy.data.collections['V19_LIVING_KITCHEN'].objects):
 if o.name.startswith('V19_upper_'):retire(o)
col=bpy.data.collections.new('V31_KITCHEN_CONTINUOUS_L');bpy.data.collections['V08_P1'].children.link(col)
def roof(y):return 5.8-abs(y-.888643619)/2.926999399
# Individual fronts, common horizontal division and continuous casing.
def wedge(name,x0,y0,x1,y1,z0,zmax=None):
 zA=roof(y0) if zmax is None else zmax;zB=roof(y1) if zmax is None else zmax
 vs=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,zA),(x1,y0,zA),(x1,y1,zB),(x0,y1,zB)]
 o=mesh(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],white)
 for p in o.data.polygons:p.use_smooth=False
 be=o.modifiers.new('Fine joinery edge','BEVEL');be.width=.0008;be.segments=2
 return o
# Return aligned exactly with the tall appliance bank, including corner.
wedge('return_casing',1.73,-.4834,3.9102,.0866,4.70)
for a,b in [(1.73,2.2902),(2.2902,2.8302),(2.8302,3.3702),(3.3702,3.9102)]:
 wedge('return_lower_front',a+.002,.0866,b-.002,.1066,4.70,5.07)
 wedge('return_upper_front',a+.002,.0866,b-.002,.1066,5.074)
# Blind L corner closes both wall runs; no open void between fronts.
wedge('corner_low',1.73,-.4834,2.075,.1066,4.35,4.70)
wedge('corner_lower_front',2.075,-.4834,2.095,.1066,4.35,4.70)
# Main wall, split at roof ridge only when necessary.
for i in range(5):
 a=.1066+i*(2.795-.1066)/5;b=.1066+(i+1)*(2.795-.1066)/5
 wedge('main_lower_case',1.73,a,2.075,b,4.35,5.07)
 wedge('main_lower_front',2.075,a+.002,2.095,b-.002,4.35,5.07)
 cuts=sorted([a,b]+([.888643619] if a<.888643619<b else []))
 for ya,yb in zip(cuts,cuts[1:]):
  wedge('main_upper_case',1.73,ya,2.075,yb,5.07)
  wedge('main_upper_front',2.075,ya+.001,2.095,yb-.001,5.074)
# P0: bed starts immediately after existing corridor wardrobe back, without intersecting it.
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
for o in bpy.data.collections['V30_BUNK'].objects:o.location.x-=.030;o.location.y-=.228
for o in bpy.data.collections['V30_CHILD_WARDROBE'].objects:
 if o.type in ('MESH','CURVE'):
  o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(black if 'pull' in o.name else white)
col=bpy.data.collections.new('V31_HALL_SCRIBES');bpy.data.collections['V08_P0'].children.link(col)
# Visible perimeter closures, preserving functional door joints.
box('hall_left_scribe',(8.75,.634,.0),(8.864,1.262,2.5),white,.0003)
box('hall_top_scribe',(8.75,.634,2.475),(9.82,1.262,2.5),white,.0003)
box('hall_bottom_scribe',(8.75,.634,0),(9.82,1.262,.06),white,.0003)
for o in bpy.data.collections['V30_HALL_JOINERY'].objects:
 if 'understair_body' in o.name or 'understair_front' in o.name:
  a,b=bounds(o)
  if o.type=='MESH':
   for v in o.data.vertices:
    if abs(v.co.z-b[2])<.0001:v.co.z+=.012 if 'body' in o.name else .018
views=[]
for id,scene,cam,label in [('kitchen','CP_V08_P1','V19_CAM_kitchen','Cozinha — armários contínuos em L'),('bunk','CP_V08_P0','V30_CAM_bunk','Beliche encostado ao início da parede'),('wardrobe','CP_V08_P0','V30_CAM_wardrobe','Roupeiro branco e puxadores pretos'),('hall','CP_V08_P0','V30_CAM_hall','Hall sem folgas periféricas')]:views.append(dict(id=id,scene=scene,camera=cam,room=label,floor='P1' if scene.endswith('P1') else 'P0'))
c=bpy.data.cameras.new('V31_CAM_kitchen_corner');ob=bpy.data.objects.new(c.name,c);bpy.data.scenes['CP_V08_P1'].collection.objects.link(ob);ob.location=(4.7,2.45,4.45);ob.rotation_euler=(Vector((2.6,.15,4.85))-ob.location).to_track_quat('-Z','Y').to_euler();c.lens=23
views.append(dict(id='kitchen-corner',scene='CP_V08_P1',camera=ob.name,room='Continuidade sobre os eletrodomésticos',floor='P1'))
(O/'views.json').write_text(json.dumps(views,indent=2),encoding='utf-8')
(O/'verification.json').write_text(json.dumps(dict(poliigon=pol,bunk_translation_m=[-.03,-.228,0],bunk_start_y=-.158,bunk_wall_x=5.175,reason='Aligned to existing corridor wardrobe rear face; no overlap with storage',hall_left_wall_x=8.75,hall_top_z=2.5,kitchen_return_front_y=.1066,kitchen_return_end_x=3.9102,status='visual_proposal'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v31.blend'),compress=True)
