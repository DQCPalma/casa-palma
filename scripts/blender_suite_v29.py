"""Confirmed opposite-wall bed and coordinated storage / TV wall."""
import bpy,bmesh,ast,math,json,random
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v29';added=[];random.seed(29)
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V29_'").replace('wrinkles=.012*','wrinkles=.002*'))
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','cushion','bounds')],type_ignores=[]),'<helpers>','exec'))
t=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='uv'],type_ignores=[]),'<uv>','exec'))
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update();archive=bpy.data.collections['V29_REPLACED'];col=bpy.data.collections.new('V29_SUITE_JOINERY');bpy.data.collections['V08_P0'].children.link(col)
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];fabric=bpy.data.materials['V21_outdoor_cream_chenille'];lacquer=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];chrome=bpy.data.materials['V08_A_chrome_fittings'];black=mat('TV_glass',(.008,.009,.011),.12,.25)
led=mat('warm_LED',(1,.75,.43),.4);bs=next(n for n in led.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Emission Color'].default_value=(1,.74,.43,1);bs.inputs['Emission Strength'].default_value=3
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
M=Matrix.Translation((6.52,3.32,0))@Matrix.Rotation(math.pi,4,'Z')
for o in list(bpy.data.collections['V17_SUITE_REFERENCE'].objects):
 if o.name.startswith(('V17_bed_base','V17_headboard','V17_mattress','V17_duvet','V17_sleep_pillow','V17_taupe_pillow','V17_lumbar_pillow','V17_blanket')):o.matrix_world=M@o.matrix_world
 else:retire(o)
# Headboard wall: oak-lined niche, side storage, overhead cabinets and reading lights.
box('headboard_oak_back',(4.965,.10,.04),(5.015,3.04,2.47),wood,.003)
for ya,yb in [(.10,.72),(2.64,3.04)]:
 box('head_side_case',(4.52,ya,.06),(4.96,yb,2.47),wood,.003)
 # Doors above and below bedside open niche.
 for za,zb in [(.10,.50),(1.12,2.44)]:box('head_side_door',(4.495,ya+.004,za),(4.52,yb-.004,zb),lacquer,.002)
 box('bedside_niche',(4.49,ya+.018,.52),(4.96,yb-.018,.545),wood,.003)
 for j in range(2):box('bedside_drawer',(4.48,ya+.015,.11+j*.18),(4.50,yb-.015,.28+j*.18),wood,.002)
 # Small ceramic bowl within niche.
 lathe('bedside_bowl',(4.67,(ya+yb)/2,.55),[(.001,0),(.045,0),(.065,.03),(.062,.035),(.02,.008),(.001,.008)],chrome,40)
for i in range(4):
 ya=.725+i*.478;yb=ya+.474
 box('head_upper_case',(4.64,ya,1.93),(4.97,yb,2.47),wood,.003)
 box('head_upper_door',(4.615,ya+.002,1.935),(4.64,yb-.002,2.46),lacquer,.002)
box('head_display_shelf',(4.64,.73,1.61),(4.96,2.63,1.637),wood,.003)
for zz in (1.62,1.92):box('head_LED',(4.65,.75,zz),(4.66,2.61,zz+.009),led,.001)
for yy in (.85,2.48):
 curve('reading_arm',[(4.94,yy,1.17),(4.74,yy,1.17),(4.69,yy,1.10)],.009,chrome)
 lathe('reading_shade',(4.69,yy,1.03),[(.06,0),(.025,.07),(.012,.08)],chrome,40)
for i in range(6):
 yy=.82+i*.075;box('niche_book',(4.78,yy,1.64),(4.91,yy+.058,1.83-(i%3)*.025),fabric,.002)
lathe('niche_vase',(4.81,2.35,1.64),[(.001,0),(.045,0),(.06,.07),(.025,.15),(.02,.15),(.02,.13)],wood)
# Opposite wall, 50cm-deep side storage and central TV recess.
box('tv_wall_back',(1.64,.10,.05),(1.68,3.04,2.47),wood,.003)
for ya,yb in [(.10,.78),(2.35,3.04)]:
 box('tv_wardrobe_case',(1.68,ya,.07),(2.13,yb,2.47),wood,.003)
 for i in range(2):
  a=ya+i*(yb-ya)/2;box('tv_wardrobe_door',(2.13,a+.003,.09),(2.15,a+(yb-ya)/2-.003,2.45),lacquer,.002)
for yy in (.78,2.33):box('tv_niche_side',(1.68,yy,.06),(2.13,yy+.02,2.47),wood,.003)
box('tv_niche_panel',(1.79,.80,.10),(1.82,2.33,2.44),lacquer,.002)
for ya in (.81,1.57):
 box('tv_base_case',(1.83,ya,.07),(2.13,ya+.745,.46),wood,.003)
 box('tv_drawer',(2.13,ya+.004,.10),(2.15,ya+.74,.34),wood,.002)
box('tv_shelf',(1.82,.80,.60),(2.13,2.33,.625),wood,.003)
for ya in (.81,1.57):box('tv_upper_door',(1.83,ya,1.97),(1.86,ya+.745,2.44),lacquer,.002)
box('TV_bezel',(1.86,.94,1.04),(1.90,2.19,1.75),black,.006)
box('TV_screen',(1.901,.953,1.053),(1.904,2.177,1.737),black,.001)
box('TV_status_LED',(1.905,1.55,1.045),(1.907,1.56,1.048),led,.001)
box('tv_accent_LED',(1.89,.82,1.94),(1.90,2.31,1.95),led,.001)
# Rug and looped textile detail, clear of TV cabinetry and doors.
box('suite_rug',(2.28,.35,.006),(4.92,2.92,.017),fabric,.008)
for i in range(1400):
 x=2.30+random.random()*2.60;y=.37+random.random()*2.53;curve('suite_rug_loop',[(x,y,.017),(x+.007,y,.024),(x+.014,y,.017)],.0015,fabric)
# Concealed strip sources. Materials alone do not provide usable room illumination.
for name,x,y,z,power in [('head',4.66,1.68,1.90,12),('tv',1.95,1.57,1.94,8)]:
 d=bpy.data.lights.new('V29_LED_'+name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=.12;d.size_y=1.5;d.color=(1,.80,.6);o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(x,y,z)
for name in added:
 o=bpy.data.objects[name]
 if o.type=='MESH' and o.active_material in (wood,fabric):uv(o,1.4 if o.active_material==wood else .25);o.data.uv_layers[-1].active_render=True
 o['status']='bespoke storage visual proposal; joinery and clearances pending detailed validation'
views=json.loads((O/'views.json').read_text(encoding='utf-8-sig'))
for id,pos,targ,lens in [('suite-head',(2.47,.35,1.48),(4.6,1.65,1.25),22),('suite-tv',(4.38,2.83,1.48),(1.86,1.57,1.23),23),('suite-wide',(2.43,2.78,1.55),(4.48,1.37,1.15),21)]:
 d=bpy.data.cameras.new('V29_CAM_'+id);o=bpy.data.objects.new(d.name,d);bpy.context.scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(targ)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=id,room='Suite principal',floor='P0',scene='CP_V08_P0',camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2),encoding='utf-8')
p=O/'verification.json';v=json.loads(p.read_text());v['suite']={'client_confirmed_wall':'former dresser wall','bed_transform':'180 degrees; x_new=6.52-x; y_new=3.32-y','TV_storage_depth_m':.51,'nominal_foot_clearance_m':.66,'head_storage_top_m':2.47,'status':'visual proposal; dimensions not fabrication-approved'};p.write_text(json.dumps(v,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v29.blend'),compress=True);print('Suite joinery saved',len(added))
