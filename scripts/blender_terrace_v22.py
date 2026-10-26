"""v22 terrace corrections: additive pool-side continuation, stone paving and sun lounge."""
import bpy,bmesh,ast,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v22';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v21.blend'
target=R/'model/blender/Casa_Palma_Master_v22.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];bpy.context.window.scene=s;bpy.context.view_layer.update()
pool=bpy.data.collections['V10_POOL_CLIENT_LAYOUT'];tree=ast.parse((R/'scripts/blender_terrace_v21.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pool_hash'],type_ignores=[]),'<hash>','exec'));before=pool_hash();poolnames={o.name for o in pool.all_objects}
col=bpy.data.collections.new('V22_TERRACE_SUNLOUNGE');bpy.data.collections['V08_P1'].children.link(col);added=[];random.seed(22)
archive=bpy.data.collections.new('V22_REPLACED_TERRACE');archive.use_fake_user=True
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V22_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)');tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','beam','uv')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];linen=bpy.data.materials['V21_outdoor_cream_chenille'];taupe=bpy.data.materials['V17_Poliigon_chenille_taupe'];stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];bronze=bpy.data.materials['V08_pool_brushed_bronze'];black=bpy.data.materials['V19_black_metal'];clay=bpy.data.materials['V19_warm_ceramic'];soil=bpy.data.materials['V09_soil'];leaf=bpy.data.materials['V19_olive_leaf'];led=bpy.data.materials['V21_LED2700K']
# Remove only the three freestanding plants on the glass-side strip and superseded shelf.
for o in list(s.objects):
 if o.name in poolnames or o.type not in ('MESH','CURVE','LIGHT'):continue
 lo,hi=bounds(o)
 remove=o.name.startswith(('V08_D_terrace_plant_0','V08_D_terrace_plant_1','V21_wall_shelf','V21_wall_LED','V21_shelf_vase'))
 if o.name.startswith('V21_') and hi[0]<2.25 and lo[1]<-3.3 and hi[1]>-5.3:remove=True
 if remove:
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
# Continuous solid facing below existing glass, same coping/soil levels as pool.
box('continuous_block',(1.60319,-5.33381,3.16),(1.84319,-2.54,3.98),stone,.003)
box('planter_outer_lip',(1.60319,-5.33381,3.98),(1.62819,-2.54,4.03),stone,.003)
box('planter_inner_lip',(1.81819,-5.33381,3.98),(1.84319,-2.54,4.03),stone,.003)
box('planter_soil',(1.63,-5.33381,3.978),(1.816,-2.54,3.982),soil,.001)
# Greige limestone appearance: physical tiles and subtle non-photographic mineral variation.
paving=mat('greige_limestone',(.43,.37,.29),.73);n=paving.node_tree.nodes;l=paving.node_tree.links;p=next(q for q in n if q.type=='BSDF_PRINCIPLED');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=22;tex.inputs['Detail'].default_value=3;ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.29,.25,.20,1);ramp.color_ramp.elements[1].color=(.49,.44,.36,1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],p.inputs['Base Color']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.0005;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
for i in range(11):
 for j in range(9):
  x=1.60319+i*.60;y=-7.93381+j*.60;X=min(x+.597,7.98319);Y=min(y+.597,-2.539)
  if X>x and Y>y:box('stone_tile',(x+.0015,y+.0015,3.1603),(X,Y,3.164),paving,.0007)
# Single timber chaise, long axis parallel to pool front; backrest inclined 28 degrees.
box('chaise_frame',(2.05,-5.10,3.32),(3.95,-4.38,3.42),wood,.018)
for x in (2.13,3.79):
 for y in (-5.03,-4.49):box('chaise_leg',(x,y,3.164),(x+.09,y+.08,3.33),wood,.009)
for i in range(17):box('chaise_slats',(2.08+i*.108,-5.07,3.42),(2.16+i*.108,-4.41,3.44),wood,.004)
cushion('chaise_mattress',(2.72,-5.075,3.43),(3.94,-4.405,3.57),linen)
st=len(added);box('backrest_board',(2.07,-5.075,3.43),(2.73,-4.405,3.47),wood,.012);cushion('backrest_pad',(2.08,-5.07,3.465),(2.73,-4.41,3.60),linen);cushion('head_pillow',(2.13,-4.97,3.59),(2.46,-4.51,3.73),taupe)
M=Matrix.Translation((2.73,0,3.43))@Matrix.Rotation(math.radians(28),4,'Y')@Matrix.Translation((-2.73,0,-3.43))
for name in added[st:]:o=bpy.data.objects[name];o.matrix_world=M@o.matrix_world
# Umbrella midway between chaise and worktop. 2.5m canopy, geometry below includes sewn panels/ribs.
cx,cy=3.12,-3.77
box('umbrella_base',(cx-.20,cy-.20,3.164),(cx+.20,cy+.20,3.21),bronze,.012)
lathe('umbrella_pole',(cx,cy,3.21),[(.023,0),(.023,2.45)],wood)
canopy=mat('umbrella_canvas',(.60,.48,.32),.9)
for k in range(8):
 vs=[];fs=[];nr=16;nt=12
 for i in range(nr+1):
  r=1.25*i/nr
  for j in range(nt+1):
   a=(k+j/nt)*math.tau/8;z=5.70-.36*(r/1.25)**.72-.055*math.sin(math.pi*j/nt)*(r/1.25);vs.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
 for i in range(nr):
  for j in range(nt):a=i*(nt+1)+j;fs.append((a,a+1,a+nt+2,a+nt+1))
 o=mesh('canopy_panel',vs,fs,canopy);o.modifiers.new('Canvas thickness','SOLIDIFY').thickness=.0015
 a=k*math.tau/8;pts=[(cx+1.25*t*math.cos(a),cy+1.25*t*math.sin(a),5.69-.36*t**.72) for t in [j/24 for j in range(25)]];curve('umbrella_rib',pts,.009,wood);beam('umbrella_strut',(cx,cy,5.16),(cx+.66*math.cos(a),cy+.66*math.sin(a),5.47),.009,wood)
lathe('umbrella_finial',(cx,cy,5.70),[(.03,0),(.035,.035),(0,.07)],bronze)
# Layered floating shelf: limestone body, bronze reveals and timber backing; above barbecue wall.
box('shelf_backing',(1.79,-2.559,4.54),(4.02,-2.539,4.77),wood,.003)
for x in [1.81+i*.045 for i in range(49)]:box('shelf_back_slats',(x,-2.574,4.55),(x+.024,-2.559,4.76),wood,.002)
box('shelf_stone',(1.78,-2.76,4.58),(4.04,-2.54,4.64),stone,.007)
box('shelf_bronze_reveal',(1.79,-2.755,4.565),(4.03,-2.55,4.58),bronze,.002)
box('shelf_recessed_LED',(1.82,-2.71,4.561),(4.00,-2.695,4.566),led,.001)
# Planting in the shallow upper channel, with dense branching and varied leaf angles.
def foliage(x,y,z,h=.4,spread=.11):
 for k in range(7):
  a=k*2.4;dx=spread*math.cos(a);dy=spread*math.sin(a);tip=z+h*(.65+.35*random.random());curve('plant_stem',[(x,y,z),(x+dx*.4,y+dy*.4,tip-.08),(x+dx,y+dy,tip)],.0015,wood)
  for j in range(10):
   t=j/10;center=Vector((x+dx*t,y+dy*t,z+(tip-z)*t));o=ell('plant_leaf',center,(.032,.010,.003),leaf);rot=Matrix.Rotation(a+j*.9,3,'Z')@Matrix.Rotation(.5,3,'Y')
   for v in o.data.vertices:v.co=center+rot@(v.co-center)
for j in range(12):foliage(1.72,-5.20+j*.22,3.982,.29+random.random()*.15,.12)
for x in (1.92,2.12,3.78):
 lathe('shelf_pot',(x,-2.65,4.64),[(0,0),(.034,0),(.045,.065),(.042,.08),(.036,.08),(.03,.055)],clay);foliage(x,-2.65,4.71,.12,.05)
# Two glass lanterns with actual frames, panes, handles and candle flames.
glass=mat('lantern_glass',(.95,.97,1),.025);p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.45
wax=mat('candle_wax',(.80,.69,.48),.65)
def lantern(x,y,z,h):
 w=.20
 for zz in (z,z+h):box('lantern_frame',(x-w/2,y-w/2,zz),(x+w/2,y+w/2,zz+.018),black,.004)
 for xx in (x-w/2,x+w/2-.009):
  for yy in (y-w/2,y+w/2-.009):box('lantern_post',(xx,yy,z),(xx+.009,yy+.009,z+h),black,.002)
 for xx in (x-w/2+.009,x+w/2-.011):box('glass_pane',(xx,y-w/2+.009,z+.018),(xx+.002,y+w/2-.009,z+h),glass,0)
 for yy in (y-w/2+.009,y+w/2-.011):box('glass_pane',(x-w/2+.01,yy,z+.018),(x+w/2-.01,yy+.002,z+h),glass,0)
 lathe('lantern_candle',(x,y,z+.018),[(0,0),(.044,0),(.044,h*.55),(0,h*.55)],wax)
 ell('flame',(x,y,z+.04+h*.55),(.008,.008,.025),led)
 curve('lantern_handle',[(x+.06*math.cos(a),y,z+h+.02+.07*math.sin(a)) for a in [i*math.pi/24 for i in range(25)]],.003,black)
 d=bpy.data.lights.new('V22_candle_light','POINT');d.energy=2;d.color=(1,.48,.15);d.shadow_soft_size=.025;o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(x,y,z+.05+h*.55)
lantern(4.25,-4.95,3.164,.38);lantern(3.73,-2.94,4.065,.28)
for name in added:
 o=bpy.data.objects[name];uv(o,.25 if o.active_material in (linen,taupe) else 1.4);o['status']='visual proposal; dimensions and outdoor specification pending'
bpy.context.view_layer.update();assert pool_hash()==before
views=[]
for ident,pos,aim,lens in [('terrace-new',(6.1,-5.05,5.1),(2.85,-3.9,4.1),24),('sunlounger',(4.95,-5.55,4.55),(2.9,-4.45,3.9),27),('shelf-lantern',(4.75,-4.2,4.95),(3.10,-2.65,4.48),34),('planter-continuity',(4.8,-5.15,4.9),(1.9,-3.8,4.0),25)]:
 d=bpy.data.cameras.new('V22_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room=ident,floor='Terrace',scene=s.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2));(O/'verification.json').write_text(json.dumps({'pool_hash_before':before,'pool_hash_after':pool_hash(),'pool_unchanged':True,'planter_extension_bounds':[[1.60319,-5.33381,3.16],[1.84319,-2.54,4.03]],'soil_level':3.982,'sunlounger_m':[1.9,.72],'umbrella_diameter_m':2.5,'counter_to_lounger_gap_m':1.2,'umbrella_base_within_gap':True,'stone_product':'visual interpretation; exact product unknown','status':'visual proposal, not approved construction'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v22 saved',len(added),'objects; pool original unchanged')
