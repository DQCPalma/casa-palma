"""Authored reference-led furniture. Existing envelopes retained; no photo textures."""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v15';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v15.blend';assert not target.exists();assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v14.blend'
added=[];replaced=[];random.seed(1515)
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V15_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.0015*math.sin(v*43)')
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
archive=bpy.data.collections.new('V15_REPLACED_FURNITURE');archive.use_fake_user=True
def retire(o):
 if o.name in archive.objects:return
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o);replaced.append(o.name)
linen=bpy.data.materials['V08_V05_C_Linho_areia'];sage=bpy.data.materials['V08_C_sage_textile'];wood=bpy.data.materials['V08_C_walnut_furniture'];stone=bpy.data.materials['V08_V05_A_Pedra_sinterizada_tipo_Neolith'];lacquer=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];mirror=bpy.data.materials['V08_A_mirror'];metal=bpy.data.materials['V08_A_chrome_fittings']
birch=wood.copy();birch.name='V15_birch_visual';p=next(n for n in birch.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for l in list(birch.node_tree.links):
 if l.to_socket==p.inputs['Base Color']:birch.node_tree.links.remove(l)
p.inputs['Base Color'].default_value=(.52,.38,.20,1)
dark=wood.copy();dark.name='V15_dark_timber';p=next(n for n in dark.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.42
catalog=[]
def finish(start,name,ref):
 objs=[bpy.data.objects[n] for n in added[start:]]
 for o in objs:o['assembly']=name;o['photo_reference']=ref;o['status']='authored interpretation; dimensions proposed, not manufacturer-certified'
 catalog.append(dict(id=name,reference=ref,objects=[o.name for o in objs]))
def rod(name,a,b,r,material):return curve(name,[a,b],r,material)
col=bpy.data.collections['V08_P1'];bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
# Floor-height window at stair axis x10.35: P1_V10.
for o in list(col.all_objects):
 if o.get('opening_id')!='P1_V10' or o.type!='MESH':continue
 if 'spandrel' in o.name:retire(o);continue
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if 'lintel' in o.name or 'cassette' in o.name:pass
  elif 'sill' in o.name:p.z-=1.07
  else:p.z=2.8+(p.z-3.87)*1.95/.88
  v.co=o.matrix_world.inverted()@p
 o['sill_above_floor']=0;o['status']='client full-height stair window; original width and head retained'
# Desk: panel supports, drawer bank and routed front lines.
for o in list(col.all_objects):
 if o.name in ('V08_N0429_P1_office','V08_N0430_P1_office','V08_N0431_P1_office'):retire(o)
st=len(added);x=9.17;y=-2.133;z=2.8
box('desk_top',(x,y,z+.73),(x+1.35,y+.55,z+.785),birch,.007)
box('desk_panel',(x+.025,y+.025,z),(x+.065,y+.525,z+.73),birch,.003)
box('desk_drawer_body',(x+1.02,y+.025,z+.04),(x+1.32,y+.515,z+.73),birch,.004)
box('desk_modesty',(x+.065,y+.02,z+.19),(x+1.02,y+.045,z+.73),birch,.003)
for j in range(3):
 zz=z+.06+j*.215;box('desk_drawer',(x+1.035,y+.515,zz),(x+1.305,y+.54,zz+.205),birch,.003);box('desk_pull',(x+1.08,y+.541,zz+.16),(x+1.25,y+.554,zz+.172),wood,.002)
finish(st,'desk','01_Messana_NY_secretaria.jpg')
# Living furniture replaced as assemblies, decorative table objects archived too.
for o in list(col.all_objects):
 if 'sofa' in o.name.lower() or o.get('assembly') in ('P1_coffee_table','P1_rug_379') or 'coffee_' in o.name:retire(o)
st=len(added)
box('sofa_plinth',(6.73,-.25,2.86),(7.80,2.40,2.99),wood,.035)
box('sofa_upholstered_base',(6.70,-.28,2.96),(7.88,2.43,3.17),linen,.09)
box('sofa_back',(6.68,-.28,3.09),(6.94,2.43,3.67),linen,.08)
for i in range(3):
 yy=-.23+i*.875;cushion('sofa_seat',(6.91,yy,3.15),(7.87,yy+.85,3.35),linen);cushion('sofa_backpad',(6.88,yy+.02,3.35),(7.11,yy+.82,3.72),linen)
box('sofa_chaise_base',(7.80,-.28,2.96),(8.60,.58,3.17),linen,.08);cushion('sofa_chaise_seat',(7.83,-.24,3.15),(8.62,.56,3.35),linen)
finish(st,'sofa','01_Kent_Avenue_NY_sala.jpg')
st=len(added);box('coffee_pedestal',(8.06,.29,2.8),(8.54,1.29,2.88),stone,.12);box('coffee_rounded_body',(7.96,.19,2.87),(8.64,1.39,3.16),stone,.17);finish(st,'coffee_table','01_Kent_Avenue_NY_sala.jpg')
st=len(added);box('rug_base',(6.64,-.55,2.804),(9.24,2.65,2.817),linen,.01)
# Thousands of short irregular fibre loops, combined in one curve object.
pts=[];cv=bpy.data.curves.new('rug_pile','CURVE');cv.dimensions='3D';cv.bevel_depth=.0017;cv.bevel_resolution=0
for i in range(5000):
 xx=random.uniform(6.66,9.22);yy=random.uniform(-.53,2.63);h=random.uniform(.012,.028);s=cv.splines.new('POLY');s.points.add(2)
 for p,co in zip(s.points,[(xx,yy,2.818),(xx+.004,yy+.006,2.818+h),(xx+.011,yy+.008,2.818)]):p.co=(*co,1)
o=bpy.data.objects.new('V15_rug_pile',cv);col.objects.link(o);cv.materials.append(linen);added.append(o.name);finish(st,'living_rug','01_Kent_Avenue_NY_sala.jpg')
st=len(added);cx=9.05;cy=1.8
for xx in (cx-.32,cx+.28):
 for yy in (cy-.29,cy+.25):box('chair_leg',(xx,yy,2.8),(xx+.045,yy+.045,3.35),wood,.006)
for xx in (cx-.34,cx+.27):box('chair_arm',(xx,cy-.35,3.38),(xx+.075,cy+.34,3.425),wood,.012)
box('chair_seat',(cx-.29,cy-.29,3.20),(cx+.29,cy+.29,3.25),wood,.01);cushion('chair_pad',(cx-.28,cy-.28,3.25),(cx+.28,cy+.28,3.31),linen)
box('chair_back',(cx-.30,cy+.25,3.30),(cx+.30,cy+.30,3.65),wood,.012);finish(st,'armchair','01_Kent_Avenue_NY_sala.jpg')
# Two matching sideboards below central living windows. Keep stair window clear.
for center in (5.015,7.015):
 st=len(added);x=center-.75;y=3.30;z=2.8
 box('sideboard_plinth',(x+.07,y+.05,z),(x+1.43,y+.43,z+.10),dark,.003)
 box('sideboard_case',(x,y,z+.10),(x+1.5,y+.48,z+.78),dark,.005)
 for i in range(3):
  xx=x+i*.50+.004;box('sideboard_door',(xx,y-.018,z+.12),(xx+.492,y,z+.755),dark,.003)
  hx=xx+.43
  curve('sideboard_wave_handle',[(hx+.008*math.sin(j*.8),y-.045,z+.30+j*.022) for j in range(16)],.012,dark)
 finish(st,'sideboard_'+str(center),'02_Ferm_Unda.jpg')
# Island retains CAD working footprint, existing cooking appliance, builder sintered stone.
st=len(added)
for o in list(col.all_objects):
 if o.name in ('V08_N0480_P1_island','V08_N0481_P1_island'):retire(o)
box('island_plinth',(3.54,1.31,2.8),(4.06,2.42,2.9),lacquer,.002)
box('island_carcass',(3.52,1.29,2.9),(4.08,2.44,3.68),lacquer,.003)
box('island_top',(3.48,1.267,3.68),(4.10,2.467,3.725),stone,.003)
for yy in (1.267,2.437):box('island_waterfall',(3.48,yy,2.8),(4.10,yy+.03,3.68),stone,.002)
for i in range(3):box('island_drawer',(4.08,1.305,2.94+i*.235),(4.10,2.429,3.16+i*.235),lacquer,.002)
finish(st,'kitchen_island','01_Holmen_Copenhaga_cozinha.jpg')
# P0 suite: padded wall/headboard, bed base and Kuben-inspired bedside cabinets.
col=bpy.data.collections['V08_P0'];bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
for o in list(col.all_objects):
 if 'master_bed_base' in o.name or 'master_headboard' in o.name or 'master_art_' in o.name or o.get('assembly')=='P0_artwork_103':retire(o)
st=len(added);box('bed_upholstered_base',(1.70,.84,.10),(3.71,2.48,.31),linen,.07)
for i in range(7):
 yy=.30+i*.39;box('headboard_panel',(1.65,yy,.12),(1.76,yy+.378,2.30),linen,.025)
finish(st,'suite_bed_headboard','01_Singer_Regents_Crescent.jpg')
for cy in (.55,2.74):
 st=len(added);x=1.79;y=cy-.22
 for xx in (x,x+.33):
  for yy in (y,y+.29):box('bedside_block_leg',(xx,yy,.02),(xx+.12,yy+.15,.25),wood,.003)
 box('bedside_case',(x,y,.25),(x+.45,y+.44,.49),wood,.003)
 box('bedside_drawer',(x+.45,y+.007,.26),(x+.468,y+.433,.476),wood,.002)
 box('bedside_pull',(x+.468,cy-.018,.36),(x+.49,cy+.018,.385),wood,.002)
 finish(st,'bedside_'+str(cy),'04_Kuben_Cabeceira.jpg')
# Child bed and cot: preserve separate inherited footprints. No loose bedding in cot.
for o in list(col.all_objects):
 if any(k in o.name.lower() for k in ('d_child_base','d_child_headboard','d_child_mattress','d_child_duvet','d_child_throw','crib_')):retire(o)
st=len(added);x=5.55;y=.40
box('toddler_base',(x,y,.03),(x+.94,y+2.05,.12),birch,.015)
box('toddler_mattress',(x+.04,y+.04,.12),(x+.90,y+2.01,.27),linen,.035)
# Rounded vertical members and top/bottom rails reproduce cutout rhythm without painted holes.
for xx in (x,x+.918):
 for i in range(18):
  yy=y+.06+i*.11
  if xx>x and i<5:continue
  box('toddler_slotted_upright',(xx,yy,.12),(xx+.022,yy+.043,.60),birch,.012)
 for zz in (.12,.57):box('toddler_rail',(xx,y+(.60 if xx>x else 0),zz),(xx+.022,y+2.05,zz+.035),birch,.012)
for yy in (y,y+2.025):
 for i in range(8):box('toddler_end_upright',(x+.06+i*.11,yy,.12),(x+.103+i*.11,yy+.025,.60),birch,.012)
 box('toddler_end_top',(x,yy,.57),(x+.94,yy+.025,.61),birch,.01)
cushion('toddler_pillow',(x+.11,y+1.55,.27),(x+.82,y+1.93,.39),linen)
finish(st,'montessori_bed','02_Cama_Montessori_Birch.jpg')
st=len(added);x=7.08;y=.98
box('cot_base',(x,y,.16),(x+.70,y+1.36,.24),birch,.025)
box('cot_mattress',(x+.035,y+.035,.24),(x+.665,y+1.325,.34),linen,.02)
for xx in (x+.02,x+.68):
 for yy in (y+.02,y+1.34):
  lathe('cot_turned_leg',(xx,yy,0),[(.02,.02),(.023,.07),(.036,.13),(.043,.18),(.043,.23)],birch,32)
  box('cot_corner',(xx-.018,yy-.018,.22),(xx+.018,yy+.018,.92),birch,.012)
 for zz in (.35,.89):rod('cot_rail',(xx,y+.02,zz),(xx,y+1.34,zz),.018,birch)
 for i in range(1,23):rod('cot_spindle',(xx,y+.02+i*1.32/23,.35),(xx,y+.02+i*1.32/23,.89),.008,birch)
for yy in (y+.02,y+1.34):
 for zz in (.35,.89):rod('cot_end_rail',(x+.02,yy,zz),(x+.68,yy,zz),.018,birch)
 for i in range(1,12):rod('cot_end_spindle',(x+.02+i*.66/12,yy,.35),(x+.02+i*.66/12,yy,.89),.008,birch)
finish(st,'cot','01_Berco_Caravan_Kalon.png')
# Bathrooms: rebuild drawer cabinetry in existing bounds, maintain builder finishes and basins.
for floor,bodyname,mirrorname,front in [('P0','V08_N0169_P0_fitting_192','V08_N0174_P0_fitting_192',1),('P0','V08_N0188_P0_fitting_215','V08_N0193_P0_fitting_215',-1),('P1','V08_N0497_P1_fitting_514','V08_N0502_P1_fitting_514',1)]:
 col=bpy.data.collections['V08_'+floor];body=bpy.data.objects[bodyname];lo,hi=bounds(body);retire(body);st=len(added)
 x,y,z=lo;X,Y,Z=hi
 box('vanity_case',(x,y,z),(X,Y,Z),lacquer,.004)
 fy=Y if front==1 else y-.02
 for row in range(2):
  zz=z+.012+row*(Z-z)/2;box('vanity_drawer',(x+.005,fy,zz),(X-.005,fy+.02,zz+(Z-z)/2-.014),lacquer,.002)
  rod('vanity_handle',((x+X)/2-.09,fy+(.035 if front==1 else -.015),zz+.12),((x+X)/2+.09,fy+(.035 if front==1 else -.015),zz+.12),.005,metal)
 mo=bpy.data.objects[mirrorname];a,b=bounds(mo);retire(mo)
 box('mirror_back',(a[0],a[1]-.025,a[2]),(b[0],b[1]+.025,b[2]),wood,.003)
 for i in range(2):
  xx=a[0]+i*(b[0]-a[0])/2;box('mirror_panel',(xx+.012,a[1]+(.027 if front==1 else -.027),a[2]+.012),(xx+(b[0]-a[0])/2-.012,a[1]+(.031 if front==1 else -.023),b[2]-.012),mirror,.001)
 finish(st,'bathroom_'+bodyname,'01_Regents_Crescent_Banho.jpg')
for rec in catalog:rec['dimensional_status']='proposal fitted to model, photo not measured specification'
(O/'catalog.json').write_text(json.dumps(dict(assets=catalog,archived=replaced,stair_window='P1_V10 floor to existing head',materials='builder specified island and WC materials retained'),indent=2))
views=json.loads((R/'model/visual-v08/views.json').read_text());views=[v for v in views if v['id'] in ['living-a','living-b','kitchen-a','office-a','suite-a','suite-b','children-a','children-b','wc-main-a','wc-children-a','wc-social-a']]
(O/'views.json').write_text(json.dumps(views,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('Saved v15',len(catalog),'assemblies',len(added),'authored objects')
