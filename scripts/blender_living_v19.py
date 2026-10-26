"""Reference-led P1 furnishing and upper kitchen cabinets. Preserve CAD and builder finishes."""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v19';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v18.blend'
target=R/'model/blender/Casa_Palma_Master_v19.blend';assert not target.exists()
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
col=bpy.data.collections.new('V19_LIVING_KITCHEN');bpy.data.collections['V08_P1'].children.link(col)
archive=bpy.data.collections.new('V19_REPLACED_FURNITURE');archive.use_fake_user=True;added=[];random.seed(19)
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V19_'").replace('wrinkles=.012*','wrinkles=.003*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)')
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','beam','uv')],type_ignores=[]),'<helpers>','exec'))
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
for o in list(bpy.data.collections['V08_P1'].all_objects):
 if o.get('assembly') in ('sofa','coffee_table','living_rug','armchair','sideboard_5.015','sideboard_7.015') or 'P1_dining_table' in o.name or any('P1_chair_'+k in o.name for k in ('401','408','415','422','429','436')) or 'dining_vase' in o.name or 'vase_branch' in o.name:retire(o)
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];boucle=bpy.data.materials['Poliigon_BoucleFabricBubbly_7827_4K'];linen=bpy.data.materials['V17_ivory_cotton'];taupe=bpy.data.materials['V17_Poliigon_chenille_taupe'];lacquer=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];kstone=bpy.data.materials['V08_V05_A_Pedra_sinterizada_tipo_Neolith']
stone=mat('decorative_limestone',(.52,.43,.31),.48);clay=mat('warm_ceramic',(.40,.31,.19),.42);bronze=mat('bronze_bowl',(.10,.065,.027),.32,.65);black=mat('black_metal',(.015,.018,.017),.3,.7);leaf=mat('olive_leaf',(.095,.13,.035),.65);fruit=mat('pear_skin',(.32,.35,.045),.46)
for m,scale,dist in ((stone,90,.002),(clay,180,.001),(fruit,250,.0003)):
 n=m.node_tree.nodes;l=m.node_tree.links;p=next(q for q in n if q.type=='BSDF_PRINCIPLED');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.25;b.inputs['Distance'].default_value=dist;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
led=mat('warm_LED',(1,.76,.42),.4);p=next(n for n in led.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(1,.73,.39,1);p.inputs['Emission Strength'].default_value=4
def bowl(name,c,r=.15,m=bronze):return lathe(name,c,[(0,0),(r*.3,0),(r*.8,r*.12),(r,r*.34),(r*.94,r*.36),(r*.72,r*.17),(0,r*.08)],m)
def books(c):
 x,y,z=c
 for j in range(2):
  box('book_pages',(x,y,z+j*.032),(x+.24,y+.17,z+j*.032+.023),linen,.001)
  for zz in (z+j*.032-.002,z+j*.032+.023):box('book_cover',(x-.004,y-.004,zz),(x+.244,y+.174,zz+.003),clay,.001)
def vase(name,c,h=.25):
 x,y,z=c;lathe(name,c,[(0,0),(.055,0),(.095,h*.25),(.08,h*.65),(.035,h),(.028,h),(.03,h*.9)],clay)
 for k in range(5):
  dx=.14*math.cos(k*2.3);dy=.12*math.sin(k*2.3);curve(name+'_branch',[(x,y,z+h*.7),(x+dx*.5,y+dy*.5,z+h+.13),(x+dx,y+dy,z+h+.28)],.0017,wood)
  for j in range(6):
   t=j/6;cx=x+dx*t;cy=y+dy*t;cz=z+h+.04+.23*t
   ell(name+'_leaf',(cx+.03*(-1)**j,cy,cz),(.039,.012,.007),leaf)
# Sofa with rounded modules, curved arms, actual sewn cushions.
box('sofa_shadow_base',(6.77,-.22,2.84),(7.76,2.38,2.94),wood,.04)
for j in range(3):
 y=-.26+j*.89;box('sofa_module',(6.70,y,2.93),(7.86,y+.88,3.22),boucle,.12)
 cushion('sofa_seat',(6.89,y+.025,3.15),(7.88,y+.86,3.38),boucle)
 box('sofa_back',(6.68,y,3.15),(6.98,y+.88,3.68),boucle,.13)
box('sofa_chaise',(7.75,-.26,2.93),(8.55,.60,3.25),boucle,.12);cushion('chaise_pad',(7.78,-.23,3.18),(8.57,.57,3.38),boucle)
for y in (-.28,2.23):box('sofa_arm',(6.78,y,3.12),(7.83,y+.20,3.58),boucle,.095)
for cy in (.22,1.12,1.96):cushion('sofa_scatter',(6.99,cy-.23,3.36),(7.21,cy+.23,3.76),taupe if cy!=1.12 else linen)
# Draped linen throw over one arm, with closely following surface.
vs=[];fs=[]
for i in range(41):
 x=7.18+.49*i/40
 for j in range(61):
  y=1.94+.57*j/60;z=3.39 if y<2.22 else 3.59 if y<2.43 else 3.59-(y-2.43)*6;z+=.009*math.sin(i*.7+j*.15);vs.append((x,y,z))
for i in range(40):
 for j in range(60):a=i*61+j;fs.append((a,a+1,a+62,a+61))
mesh('sofa_throw',vs,fs,taupe)
# Oval limestone table and fluted side table.
o=lathe('coffee_pedestal',(8.34,1.20,2.8),[(0,0),(.23,0),(.26,.03),(.26,.30),(0,.30)],stone)
o=lathe('coffee_oval_top',(0,0,0),[(0,0),(.98,0),(1,.025),(.99,.075),(0,.075)],stone);o.location=(8.34,1.20,3.10);o.scale=(.43,.68,1)
lathe('side_table',(8.20,2.55,2.8),[(0,0),(.18,0),(.18,.42),(.22,.42),(.22,.46),(0,.46)],stone)
for i in range(16):
 a=i*math.tau/16;curve('side_table_flute',[(8.20+.181*math.cos(a),2.55+.181*math.sin(a),2.83),(8.20+.181*math.cos(a),2.55+.181*math.sin(a),3.21)],.012,stone)
books((8.18,1.31,3.175));bowl('coffee_bowl',(8.43,.91,3.175),.12);vase('coffee_vase',(8.28,1.53,3.24),.17);bowl('side_table_bowl',(8.20,2.55,3.26),.085)
# Woven area rug, pattern is actual yarn geometry.
box('rug_back',(6.64,-.48,2.806),(9.26,2.85,2.817),linen,.01)
cv=bpy.data.curves.new('V19_rug_yarn','CURVE');cv.dimensions='3D';cv.bevel_depth=.0023;cv.bevel_resolution=1;cv.materials.append(linen);cv.materials.append(taupe)
for i in range(150):
 for j in range(190):
  x=6.66+i*.0173;y=-.46+j*.0173;h=.004+random.random()*.003;s=cv.splines.new('POLY');s.points.add(4);s.material_index=1 if (i//18+j//18)%4==0 else 0
  for p,v in zip(s.points,[(x,y,2.819),(x+.003,y+.003,2.819+h),(x+.006,y+.007,2.821+h),(x+.01,y+.010,2.819+h),(x+.013,y+.014,2.819)]):p.co=(*v,1)
o=bpy.data.objects.new('V19_rug_yarn',cv);col.objects.link(o);added.append(o.name)
# Matching low oak sideboards below existing living windows.
for cx in (5.015,7.015):
 x=cx-.75;y=3.30
 box('sideboard_plinth',(x+.05,y+.04,2.80),(x+1.45,y+.43,2.88),wood,.003)
 box('sideboard_case',(x,y,2.88),(x+1.50,y+.48,3.58),wood,.005)
 for i in range(3):box('sideboard_front',(x+.006+i*.50,y-.02,2.90),(x+.494+i*.50,y,3.55),wood,.003)
 books((cx-.25,3.40,3.58));vase('sideboard_vase',(cx+.42,3.53,3.58),.22)
 lathe('lamp_base',(cx-.48,3.51,3.58),[(0,0),(.09,0),(.11,.07),(.08,.14),(.025,.16),(0,.16)],bronze)
 lathe('lamp_shade',(cx-.48,3.51,3.74),[(.13,0),(.11,.20),(.105,.20),(.125,0)],linen)
# Dining table: same inherited envelope; six bespoke curved-back oak chairs.
box('dining_top',(4.92,.45,3.52),(5.76,2.28,3.59),wood,.055)
for y in (.76,1.96):box('dining_slab_leg',(5.13,y,2.8),(5.55,y+.09,3.52),wood,.012)
def chair(cx,cy,angle,wide=False):
 st=len(added);w=.57 if wide else .44;d=.55 if wide else .43
 for x in (-w*.42,w*.42):
  for y in (-d*.40,d*.40):beam('chair_leg',(x*1.08,y*1.12,0),(x,y,.48),.036,wood)
 box('chair_seat_wood',(-w/2,-d/2,.40),(w/2,d/2,.445),wood,.035)
 cushion('chair_seat_pad',(-w*.47,-d*.47,.44),(w*.47,d*.47,.50),linen)
 for x in (-w*.42,w*.42):beam('chair_backpost',(x,d*.37,.43),(x,d*.52,.79),.032,wood)
 # Solid bent backrest panel with rounded edges and upholstered face.
 vs=[];fs=[];N=40
 for i in range(N+1):
  a=-1+2*i/N;xx=w*.49*a;yy=d*.48+.10*(1-a*a)
  for off,z in ((0,.65),(.035,.65),(.035,.81),(0,.81)):vs.append((xx,yy+off,z))
 for i in range(N):
  for k in range(4):a=i*4+k;b=i*4+(k+1)%4;fs.append((a,b,b+4,a+4))
 fs.extend([(3,2,1,0),tuple(N*4+k for k in range(4))]);o=mesh('chair_curved_back',vs,fs,wood);b=o.modifiers.new('Soft edge','BEVEL');b.width=.009;b.segments=3
 M=Matrix.Translation((cx,cy,2.8))@Matrix.Rotation(angle,4,'Z')
 for n in added[st:]:o=bpy.data.objects[n];o.matrix_world=M@o.matrix_world
for cx,cy,a in [(4.58,.92,math.pi/2),(4.58,1.82,math.pi/2),(6.10,.92,-math.pi/2),(6.10,1.82,-math.pi/2),(5.34,2.65,0),(5.34,.08,math.pi)]:chair(cx,cy,a)
chair(9.03,2.00,-math.pi/2,True);bowl('dining_bowl',(5.34,1.36,3.59),.23)
# Upper kitchen cupboards: actual panels, fronts, shelving, 62cm clear above worktop.
upper=[]
for i in range(5):
 y=.20+i*.52;st=len(added)
 box('upper_back',(1.73,y,4.35),(1.75,y+.515,5.07),lacquer,.002)
 for yy in (y,y+.497):box('upper_gable',(1.75,yy,4.35),(2.075,yy+.018,5.07),lacquer,.002)
 for z in (4.35,4.69,5.052):box('upper_shelf',(1.75,y+.018,z),(2.075,y+.497,z+.018),lacquer,.002)
 box('upper_door',(2.075,y+.003,4.35),(2.095,y+.512,5.07),lacquer,.003)
 box('upper_recess_pull',(2.094,y+.045,4.365),(2.104,y+.47,4.377),black,.001)
 upper.extend(added[st:])
box('under_cabinet_LED',(2.025,.24,4.338),(2.042,2.75,4.348),led,.001)
for y in (.7,1.6,2.5):
 d=bpy.data.lights.new('V19_under_cabinet','AREA');d.energy=10;d.shape='RECTANGLE';d.size=.20;d.size_y=.70;d.color=(1,.79,.55);o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(2.01,y,4.33)
# Accessories kept off the island cooking zone.
vase('kitchen_vase',(2.04,.60,3.73),.20);bowl('counter_fruit_bowl',(2.05,2.90,3.73),.17,clay)
for i in range(7):
 a=i*2.4;xx=2.05+.09*math.cos(a);yy=2.90+.09*math.sin(a);ell('pear',(xx,yy,3.82),(.037,.034,.043),fruit);curve('fruit_stem',[(xx,yy,3.86),(xx+.004,yy,3.878)],.002,wood)
for y in (.95,1.15):box('chopping_board',(1.77,y,3.73),(1.80,y+.18,4.04),wood,.012)
# Roof-aware ceiling pendants.
def roof(y):return 5.8-abs(y-.888643619)/2.926999399
for name,c in [('island',(3.79,1.87,4.75)),('dining',(5.34,1.36,4.75))]:
 x,y,z=c
 if name=='island':box('linear_pendant',(x-.025,y-.52,z),(x+.025,y+.52,z+.045),black,.004);box('linear_diffuser',(x-.018,y-.50,z-.002),(x+.018,y+.50,z),led,.001)
 else:lathe('dining_pendant',c,[(0,0),(.30,0),(.30,.035),(.24,.085),(.06,.12),(0,.12)],stone)
 for yy in ([y-.40,y+.40] if name=='island' else [y]):curve('pendant_cable',[(x,yy,z+.05),(x,yy,roof(yy)-.035)],.0015,black)
# Curtains on living windows; behind sideboards, clear of kitchen counter/stair opening.
for lo,hi in ((4.13,5.90),(6.13,7.90),(8.16,9.72)):
 curve('curtain_track',[(lo-.08,3.81,4.77),(hi+.08,3.81,4.77)],.006,black)
 for x0 in (lo-.06,hi-.12):
  vs=[];fs=[];nx=30;nz=36
  for i in range(nx+1):
   x=x0+.18*i/nx
   for j in range(nz+1):z=2.82+1.92*j/nz;y=3.815+.012*math.cos(i/nx*math.tau*4)+.002*math.sin(j*.4);vs.append((x,y,z))
  for i in range(nx):
   for j in range(nz):a=i*(nz+1)+j;fs.append((a,a+1,a+nz+2,a+nz+1))
  o=mesh('linen_curtain',vs,fs,linen);o.modifiers.new('Fabric thickness','SOLIDIFY').thickness=.001
# Wall relief on the solid front wall, not over the short CAD windows.
box('art_frame',(6.30,-2.025,3.44),(7.40,-1.985,4.42),wood,.004)
box('art_relief',(6.32,-1.984,3.46),(7.38,-1.98,4.40),stone,.001)
for k in range(6):curve('art_lines',[(6.34+i*.02,-1.976,3.51+k*.13+.035*math.sin(i*.17+k)) for i in range(52)],.0015,clay)
# Metric mapping and source metadata.
for name in added:
 o=bpy.data.objects[name];o['reference']='sala e cozinha.png / sala e cozinha 1.png';o['status']='visual furniture proposal';uv(o,.25 if o.active_material==taupe else .60 if o.active_material==boucle else 1.4)
for name in upper:
 o=bpy.data.objects[name];o['status']='proposed upper cabinetry; builder lacquer finish; dimensions not fabrication-approved'
for name in upper:
 o=bpy.data.objects[name]
 for v in o.data.vertices:assert v.co.z<roof(v.co.y)-.025
views=[];s=bpy.data.scenes['CP_V08_P1']
for ident,loc,aim,lens in [('living-kitchen',(9.3,3.38,4.35),(4.8,1.2,3.8),23),('living',(9.3,-.85,4.28),(7.25,1.20,3.45),24),('kitchen',(5.50,-.80,4.35),(2.1,1.70,4.1),25),('dining',(6.52,2.90,4.25),(4.72,1.28,3.64),24),('decor',(8.9,2.85,4.0),(8.1,1.2,3.25),32)]:
 d=bpy.data.cameras.new('V19_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room=ident,floor='P1',scene=s.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'verification.json').write_text(json.dumps({'upper_cabinets':5,'cabinet_bounds':[[1.73,.20,4.35],[2.104,2.795,5.07]],'counter_to_upper_clearance_m':.62,'roof_clearance_minimum_m':.025,'roof_test':'all authored cabinet vertices pass','kitchen_finishes':'existing lacquer and Neolith-type retained','island_footprint':'unchanged; photo 4-stool island not adopted','poliiigon_assets':[7827,7760,7442],'status':'visual study, circulation pending'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v19 saved:',len(added),'objects; 5 upper cabinets verified below roof')
