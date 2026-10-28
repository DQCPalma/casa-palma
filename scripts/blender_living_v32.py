import bpy,bmesh,ast,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v32';O.mkdir(exist_ok=True);added=[]
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v31.blend'
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V32_'"));exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','mat','bounds')],type_ignores=[]),'<helpers>','exec'))
col=bpy.data.collections.new('V32_GLASS_L_TV');bpy.data.collections['V08_P1'].children.link(col)
a=bpy.data.collections.new('V32_ARCHIVED');a.use_fake_user=True;o=bpy.data.objects['V08_N0378_P1_TV']
for c in list(o.users_collection):c.objects.unlink(o)
a.objects.link(o)
glass=mat('clear_guard',(.96,.985,1),.025);n=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Transmission Weight'].default_value=1;n.inputs['IOR'].default_value=1.45
metal=mat('brushed_base',(.12,.13,.12),.3,.8)
for i,(a0,a1) in enumerate([(-.048,.846),(.852,1.743),(1.749,2.641)]):box('glass_long',(9.792,a0,2.86),(9.808,a1,3.90),glass,.001)
box('glass_office',(9.97,-.307,2.86),(10.97,-.291,3.90),glass,.001)
box('base_long',(9.765,-.048,2.8),(9.835,2.641,2.88),metal,.003)
box('base_office',(9.97,-.334,2.8),(10.97,-.264,2.88),metal,.003)
for name in ['V08_N0380_P1_TV','V08_N0381_P1_TV']:
 bpy.data.objects[name].matrix_world=Matrix.Translation((-.08,0,-.13))@bpy.data.objects[name].matrix_world
box('TV_pedestal',(9.57,.99,3.275),(9.65,1.29,3.35),metal,.008)
box('TV_foot',(9.48,.87,3.27),(9.71,1.41,3.285),metal,.008)
# Each original chair component follows its nearest seat centre.
centres=[(4.58,.92),(4.58,1.82),(6.1,.92),(6.1,1.82),(5.34,2.65),(5.34,.08)]
shifts=[(.18,0,0),(.18,0,0),(-.18,0,0),(-.18,0,0),(0,-.18,0),(0,.18,0)]
for o in list(bpy.context.scene.objects):
 if o.name.startswith('V19_chair_'):
  lo,hi=bounds(o);c=(Vector(lo)+Vector(hi))/2;i=min(range(6),key=lambda i:(c.x-centres[i][0])**2+(c.y-centres[i][1])**2);o.matrix_world=Matrix.Translation(shifts[i])@o.matrix_world
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True))
views=[]
def view(id,room,floor,cam=None,pos=None,target=None,lens=22):
 scene='CP_V08_'+('P0' if floor=='P0' else 'P1')
 if pos:
  d=bpy.data.cameras.new('V32_CAM_'+id);o=bpy.data.objects.new(d.name,d);bpy.data.scenes[scene].collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.03;cam=o.name
 views.append(dict(id=id,room=room,floor=floor,scene=scene,camera=cam))
base=json.loads((R/'model/visual-v28/views.json').read_text(encoding='utf-8-sig'))
for v in base:
 if v['id'].startswith('wc-'):view(v['id'],v['room'],v['floor'],v['camera'])
groups=[('hall','Hall e escadas','P0',['V30_CAM_hall','V08_CAM_hall-a','V08_CAM_hall-b']),('suite','Suite principal','P0',['V29_CAM_suite-head','V29_CAM_suite-tv','V29_CAM_suite-wide']),('children','Quarto das crianças','P0',['V30_CAM_bunk','V30_CAM_bunk-detail','V30_CAM_wardrobe']),('living','Sala','P1',['V19_CAM_living','V19_CAM_living-kitchen','V30_CAM_sideboards']),('kitchen','Cozinha','P1',['V19_CAM_kitchen','V31_CAM_kitchen_corner','V19_CAM_living-kitchen']),('dining','Jantar','P1',['V19_CAM_dining','V19_CAM_decor']),('office','Escritório','P1',['V20_CAM_office-wide','V20_CAM_office-detail','V20_CAM_office-decor']),('terrace','Terraço','T',['V21_CAM_terrace-overview','V21_CAM_outdoor-kitchen','V26_CAM_pool-overview','V23_CAM_lounge-planter'])]
for key,room,floor,cams in groups:
 for i,c in enumerate(cams):view(key+'-'+str(i+1),room,floor,c)
extras=[('hall-4','Hall e escadas','P0',(9.15,-1.75,1.5),(9.8,.4,1.4),18),('suite-4','Suite principal','P0',(2.5,.2,1.25),(4.7,1.7,1.2),22),('children-4','Quarto das crianças','P0',(7.8,2.8,1.4),(5.8,.7,1.2),18),('living-4','Sala','P1',(6.7,1.6,4.1),(9.8,1,3.6),24),('kitchen-4','Cozinha','P1',(4.2,3,4.2),(2.2,1,3.8),22),('dining-3','Jantar','P1',(6.7,2.8,4.1),(5.3,1.3,3.4),24),('dining-4','Jantar','P1',(4.1,.05,4),(5.3,1.8,3.5),23),('office-4','Escritório','P1',(8.6,.8,4.2),(10,-1,3.5),22)]
for id,room,floor,pos,target,lens in extras:view(id,room,floor,pos=pos,target=target,lens=lens)
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'verification.json').write_text(json.dumps({'guard_height_m':1.1,'status':'working_assumption_not_construction_approval','glass_thickness_visual_m':.016,'chair_shift_m':.18,'poliigon':pol,'views':len(views)},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v32.blend'),compress=True)
print('saved',len(views))
