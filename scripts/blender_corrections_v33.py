import bpy,bmesh,ast,json,math
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v33';O.mkdir(exist_ok=True);added=[]
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v32.blend'
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V33_'"));exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','mat','bounds','curve')],type_ignores=[]),'<helpers>','exec'))
a=bpy.data.collections.new('V33_ARCHIVE');a.use_fake_user=True
white=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];black=mat('satin_black',(.015,.017,.018),.28,.65)
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 a.objects.link(o)
def shift(o,d):o.matrix_world=Matrix.Translation(d)@o.matrix_world
def extend(o,axis,old,new):
 o.data=o.data.copy()
 for v in o.data.vertices:
  w=o.matrix_world@v.co
  if abs(w[axis]-old)<.001:w[axis]=new;v.co=o.matrix_world.inverted()@w
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update();col=bpy.data.collections.new('V33_P0_JOINERY');bpy.data.collections['V08_P0'].children.link(col)
doors=[]
for o in list(bpy.context.scene.objects):
 if not o.name.startswith('V08_CAD_DOOR_LEAF'):continue
 lo,hi=bounds(o)
 if lo[2]>1:continue
 o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(white);doors.append(o.name)
 axis=0 if hi[0]-lo[0]<.1 else 1;long=1-axis;c=[(lo[i]+hi[i])/2 for i in range(3)];c[long]=hi[long]-.12;c[2]=1.02
 for sign in [-1,1]:
  p=c.copy();p[axis]=(hi[axis] if sign>0 else lo[axis])+sign*.004
  lo2=[p[i]-.026 for i in range(3)];hi2=[p[i]+.026 for i in range(3)];lo2[axis]=p[axis]-.004;hi2[axis]=p[axis]+.004
  box('lever_rosette',lo2,hi2,black,.008)
  p2=p.copy();p2[axis]+=sign*.045;p3=p2.copy();p3[long]-=.11
  curve('door_lever',[p,p2,p3],.009,black)
# Face alignment without moving backs.
for o in list(bpy.context.scene.objects):
 if o.name.startswith('V29_head_upper_door'):shift(o,(-.12,0,0))
 if o.name.startswith('V29_head_upper_case'):extend(o,0,4.64,4.52)
 if o.name.startswith('V29_tv_upper_door'):shift(o,(.29,0,0))
for ya,yb in [(.81,1.555),(1.57,2.315)]:
 box('TV_upper_case',(1.82,ya,1.97),(2.13,yb,1.99),white,.002)
 for yy in [ya,yb-.018]:box('TV_upper_side',(1.82,yy,1.97),(2.13,yy+.018,2.44),white,.002)
# Hall-facing wardrobe replaces existing study block, not the new entry wardrobe.
retire(bpy.data.objects['V08_N0148_P0_corridorWardrobe_169'])
x,X=5.175,7.15;y,Y=-1.078,-.158
for xx in [x,X-.02]:box('hall_wardrobe_side',(xx,y,.02),(xx+.02,Y,2.5),white,.002)
box('hall_wardrobe_back',(x,Y-.02,.02),(X,Y,2.5),white,.002)
for zz in [.02,2.48]:box('hall_wardrobe_horizontal',(x,y,zz),(X,Y,zz+.02),white,.002)
for i in range(4):
 xa=x+i*(X-x)/4;xb=x+(i+1)*(X-x)/4
 box('hall_wardrobe_door',(xa+.003,y-.023,.055),(xb-.003,y,2.475),white,.003)
 curve('hall_wardrobe_pull',[(xb-.055,y-.044,1.05),(xb-.055,y-.044,1.35)],.006,black)
 for z in [.35,1.85]:box('hall_wardrobe_shelf',(xa+.02,y+.04,z),(xb-.02,Y-.02,z+.018),white,.002)
# Reversible opening in the partition to expose corridor fronts.
cut=box('wardrobe_opening',(x+.02,-1.09,.04),(X-.02,-.90,2.48),white,0);cut.hide_render=True;cut.display_type='WIRE'
for o in bpy.context.scene.objects:
 if o.name=='V08_CAD_P0_W02':
  m=o.modifiers.new('V33 wardrobe corridor opening','BOOLEAN');m.operation='DIFFERENCE';m.object=cut
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update();col=bpy.data.collections.new('V33_P1_DETAILS');bpy.data.collections['V08_P1'].children.link(col)
o=bpy.data.objects['V08_N0379_P1_TV'];lo,hi=bounds(o);o.data=o.data.copy()
for v in o.data.vertices:
 w=o.matrix_world@v.co;w.y=-.048+(w.y-lo[1])/(hi[1]-lo[1])*(2.641+.048);v.co=o.matrix_world.inverted()@w
for o in list(bpy.context.scene.objects):
 if o.name.startswith('V08_N') and 'breakfast' in o.name:
  n=int(o.name[5:9])
  if 506<=n<=520:shift(o,(0,.43,0))
# Close end of appliance run against the WC wall end; retain appliance dimensions.
box('kitchen_end_storage',(3.9102,-.4834,2.8),(4.159,.0866,4.70),white,.002)
box('kitchen_end_front',(3.913,.0866,2.84),(4.156,.1066,4.68),white,.002)
curve('kitchen_end_pull',[(4.11,.125,3.25),(4.11,.125,3.55)],.005,black)
# Upper extension to roof follows existing fitted profile.
z0=4.70;y0=-.4834;y1=.1066;x0=3.9102;x1=4.159
roof=lambda y:5.8-abs(y-.888643619)/2.926999399
mesh('kitchen_end_upper',[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,roof(y0)),(x1,y0,roof(y0)),(x1,y1,roof(y1)),(x0,y1,roof(y1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],white)
# Floor lantern from centre to end of lounge, between pool and bench.
for o in list(bpy.context.scene.objects):
 if not o.name.startswith('V22_'):continue
 if o.type in ('MESH','CURVE'):
  lo,hi=bounds(o);c=(Vector(lo)+Vector(hi))/2
 else:c=o.location
 if abs(c.x-4.25)<.2 and abs(c.y+4.95)<.2 and 3.15<c.z<3.8:shift(o,(1.32,.02,0))
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None;pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True))
views=[]
def view(id,room,scene,cam):views.append(dict(id=id,room=room,floor='P0' if scene.endswith('P0') else 'P1',scene=scene,camera=cam))
for id,room,scene,cam in [('suite-head','Suite cabeceira','CP_V08_P0','V29_CAM_suite-head'),('suite-tv','Suite TV','CP_V08_P0','V29_CAM_suite-tv'),('doors','Portas brancas','CP_V08_P0','V08_CAM_hall-b'),('living','Movel TV','CP_V08_P1','V32_CAM_living-4'),('kitchen','Cozinha','CP_V08_P1','V31_CAM_kitchen_corner'),('stools','Bancos cozinha','CP_V08_P1','V32_CAM_kitchen-4'),('terrace','Lanterna','CP_V08_P1','V23_CAM_lounge-planter')]:view(id,room,scene,cam)
d=bpy.data.cameras.new('V33_CAM_corridor');o=bpy.data.objects.new(d.name,d);bpy.data.scenes['CP_V08_P0'].collection.objects.link(o);o.location=(7.8,-1.6,1.4);o.rotation_euler=(Vector((6.1,-1.05,1.2))-o.location).to_track_quat('-Z','Y').to_euler();d.lens=16;view('corridor','Roupeiro do corredor','CP_V08_P0',o.name)
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8');(O/'verification.json').write_text(json.dumps(dict(doors=doors,poliigon=pol,wardrobe_width=1.975,tv_width=2.689,stool_shift=.43,shower='awaiting identification'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v33.blend'),compress=True)
