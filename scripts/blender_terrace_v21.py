"""Terrace v21: preserve pool, add outdoor kitchen and entry-left L lounge."""
import bpy,bmesh,ast,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v21';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v20.blend'
target=R/'model/blender/Casa_Palma_Master_v21.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];bpy.context.window.scene=s;bpy.context.view_layer.update()
pool=bpy.data.collections['V10_POOL_CLIENT_LAYOUT']
def pool_hash():
 d=[]
 for o in sorted(pool.all_objects,key=lambda o:o.name):
  d.append([o.name,[list(r) for r in o.matrix_world],[m.name for m in o.data.materials] if o.type in ('MESH','CURVE') else [],[list(v.co) for v in o.data.vertices] if o.type=='MESH' else []])
 return hashlib.sha256(json.dumps(d).encode()).hexdigest()
before=pool_hash();pool_names={o.name for o in pool.all_objects}
col=bpy.data.collections.new('V21_TERRACE_LOUNGE_KITCHEN');bpy.data.collections['V08_P1'].children.link(col);added=[];random.seed(21)
archive=bpy.data.collections.new('V21_REPLACED_TERRACE');archive.use_fake_user=True
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V21_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)')
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','beam','uv')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];linen=bpy.data.materials['FabricPlainGreyChenille019_4K'];taupe=bpy.data.materials['V17_Poliigon_chenille_taupe'];clay=bpy.data.materials['V19_warm_ceramic'];leaf=bpy.data.materials['V19_olive_leaf'];stone=bpy.data.materials['V19_decorative_limestone'];black=bpy.data.materials['V19_black_metal'];bronze=bpy.data.materials['V19_bronze_bowl']
metal=mat('brushed_steel',(.31,.33,.34),.23,.85);dark=mat('grill_enamel',(.025,.028,.027),.22,.7);soil=mat('soil',(.025,.018,.009),.95)
glass=mat('fridge_glass',(.8,.9,.9),.08);p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=.95;p.inputs['IOR'].default_value=1.45
led=mat('LED2700K',(1,.62,.25),.4);p=next(n for n in led.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Emission Color'].default_value=(1,.54,.17,1);p.inputs['Emission Strength'].default_value=5
for o in list(s.objects):
 if o.name in pool_names:continue
 if any(k in o.name for k in ['P1_barbecue','P1_terrace_table','terrace_tray','terrace_candle','terrace_plant_3','POOL_bench_']):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
# Counter, on the outside of WC wall, not on terrace glazing.
box('counter_plinth',(1.79,-3.08,3.16),(4.03,-2.58,3.25),dark,.004)
box('counter_carcass',(1.76,-3.15,3.25),(4.06,-2.56,4.02),stone,.005)
top=box('counter_top',(1.74,-3.18,4.02),(4.08,-2.54,4.065),stone,.007)
# Sink cut-out plus inset metal bowl, with actual hollow opening.
cut=box('sink_cutter',(1.84,-3.07,3.78),(2.25,-2.68,4.10),metal,.035);cut.hide_render=True;cut.display_type='WIRE'
for obj in (top,bpy.data.objects['V21_counter_carcass']):m=obj.modifiers.new('Sink opening','BOOLEAN');m.operation='DIFFERENCE';m.object=cut
box('sink_bottom',(1.85,-3.06,3.82),(2.24,-2.69,3.835),metal,.025)
for x in (1.84,2.235):box('sink_side',(x,-3.07,3.82),(x+.015,-2.68,4.055),metal,.006)
for y in (-3.07,-2.695):box('sink_side',(1.85,y,3.82),(2.24,y+.015,4.055),metal,.006)
curve('tap',[(2.06,-2.62,4.06),(2.06,-2.62,4.35),(2.06,-2.66,4.40),(2.06,-2.82,4.40),(2.06,-2.86,4.35)],.011,metal)
lathe('drain',(2.04,-2.87,3.837),[(0,0),(.025,0),(.025,.002),(0,.002)],dark)
# Fluted doors and fridge insert.
for x in [1.78+i*.035 for i in range(15)]+[2.34+i*.035 for i in range(24)]:box('timber_slat',(x,-3.169,3.28),(x+.024,-3.15,3.98),wood,.003)
# Hollow fridge front framed over dark cabinet, shelves visible through glass.
box('fridge_interior',(3.25,-3.185,3.27),(4.02,-3.17,3.99),dark,.012)
for x in (3.25,3.995):box('fridge_frame',(x,-3.215,3.27),(x+.025,-3.18,3.99),metal,.003)
for z in (3.27,3.965):box('fridge_frame',(3.25,-3.215,z),(4.02,-3.18,z+.025),metal,.003)
box('fridge_glass',(3.28,-3.211,3.30),(3.99,-3.205,3.96),glass,.002)
for z in (3.39,3.62,3.84):
 box('fridge_shelf',(3.29,-3.201,z),(3.98,-3.19,z+.008),metal,.001)
 for i in range(7):lathe('bottle',(3.34+i*.09,-3.197,z+.012),[(0,0),(.021,0),(.021,.11),(.009,.13),(.009,.16),(0,.16)],clay,24)
curve('fridge_handle',[(3.95,-3.24,3.44),(3.95,-3.24,3.84)],.008,metal)
# Rounded BBQ hood and detailed fascia, hinges, handle, thermometer and four controls.
box('grill_base',(2.38,-3.16,4.065),(3.18,-2.59,4.17),metal,.012)
vs=[];fs=[];N=40
for x in (2.40,3.16):
 for i in range(N+1):a=math.pi*i/N;vs.append((x,-2.87-.265*math.cos(a),4.17+.255*math.sin(a)))
for i in range(N):fs.append((i,i+1,N+2+i,N+1+i))
fs.extend([tuple(range(N,-1,-1)),tuple(range(N+1,2*N+2))]);o=mesh('grill_hood',vs,fs,dark);o.modifiers.new('Metal thickness','SOLIDIFY').thickness=.003
curve('grill_handle',[(2.49,-3.19,4.25),(2.49,-3.23,4.25),(3.07,-3.23,4.25),(3.07,-3.19,4.25)],.011,metal)
for i in range(4):ell('grill_control',(2.49+i*.18,-3.17,4.115),(.025,.012,.025),dark)
ell('thermometer',(2.78,-3.07,4.33),(.028,.008,.022),metal)
for x in (2.43,3.12):box('grill_hinge',(x,-2.59,4.14),(x+.025,-2.57,4.22),metal,.004)
# Back splash and wall light recess. No new roof/pergola invented.
box('backsplash',(1.75,-2.55,4.065),(4.08,-2.535,4.56),stone,.003)
box('wall_shelf',(1.80,-2.71,4.61),(4.02,-2.54,4.66),wood,.005)
box('wall_LED',(1.83,-2.695,4.604),(3.99,-2.68,4.61),led,.001)
# Bench L at +X side: left when exiting towards -Y. Seats at 45cm above terrace.
for lo,hi in [((7.25,-4.85,3.27),(7.93,-2.64,3.53)),((5.78,-4.85,3.27),(7.25,-4.17,3.53))]:box('bench_body',lo,hi,stone,.015)
box('bench_back_long',(7.79,-4.85,3.53),(7.93,-2.64,4.01),stone,.012)
box('bench_back_return',(5.78,-4.85,3.53),(7.79,-4.72,4.01),stone,.012)
for j in range(3):
 y=-4.14+j*.49;cushion('bench_seat',(7.27,y,3.53),(7.77,y+.48,3.64),linen);cushion('bench_back_pad',(7.69,y,3.64),(7.81,y+.48,3.99),linen)
for j in range(3):
 x=5.80+j*.65;cushion('bench_seat',(x,-4.71,3.53),(x+.64,-4.19,3.64),linen);cushion('bench_back_pad',(x,-4.77,3.64),(x+.64,-4.64,3.99),linen)
for y in (-3.85,-2.92):cushion('scatter',(7.46,y,3.65),(7.66,y+.33,3.97),taupe)
for x in (6.02,6.86):cushion('scatter',(x,-4.60,3.65),(x+.33,-4.40,3.97),taupe)
box('bench_LED_long',(7.29,-4.16,3.28),(7.30,-2.72,3.29),led,.001)
box('bench_LED_return',(5.87,-4.21,3.28),(7.30,-4.20,3.29),led,.001)
box('coffee_base',(6.18,-3.77,3.16),(6.83,-3.22,3.48),stone,.012)
box('coffee_top',(6.13,-3.82,3.48),(6.88,-3.17,3.52),stone,.015)
# Pots with branching foliage, with local leaf rotations.
def plant(x,y,z,h=.7):
 lathe('planter',(x,y,z),[(0,0),(.14,0),(.18,.28),(.17,.33),(.15,.33),(.14,.28)],stone)
 lathe('soil',(x,y,z+.285),[(0,0),(.145,0)],soil)
 for k in range(8):
  a=k*2.4;dx=.22*math.cos(a);dy=.22*math.sin(a);tip=z+.33+h*(.7+.3*random.random())
  curve('branch',[(x,y,z+.30),(x+dx*.5,y+dy*.5,tip-.15),(x+dx,y+dy,tip)],.003,wood)
  for j in range(10):
   t=j/10;cx=x+dx*t;cy=y+dy*t;cz=z+.35+(tip-z-.35)*t
   o=ell('leaf',(cx+.027*(-1)**j,cy,cz),(.045,.012,.004),leaf)
   center=Vector((cx+.027*(-1)**j,cy,cz));from mathutils import Matrix
   M=Matrix.Rotation(a+j*.7,3,'Z')@Matrix.Rotation(.4,3,'Y')
   for v in o.data.vertices:v.co=center+M@(v.co-center)
for x,y,h in [(7.66,-4.99,.75),(6.80,-5.02,.68),(5.93,-5.02,.62),(7.69,-2.46,.8),(1.95,-3.68,1.05)]:plant(x,y,3.16,h)
# Bowls, lanterns, shelf vessels and small candles.
for x in (2.0,2.18,3.71,3.90):lathe('shelf_vase',(x,-2.62,4.66),[(0,0),(.035,0),(.05,.07),(.022,.13),(.017,.13),(.017,.11)],clay)
lathe('table_bowl',(6.50,-3.48,3.52),[(0,0),(.13,0),(.17,.07),(.16,.08),(.08,.02),(0,.02)],stone)
for x in (6.16,6.30):lathe('candle',(x,-3.35,3.52),[(0,0),(.035,0),(.035,.08),(0,.08)],led)
def area(name,pos,aim,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=(1,.61,.30);d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);col.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
for x in (2.2,3.5):area('V21_wall_wash',(x,-2.68,4.59),(x,-2.95,4.05),18,.4)
for y in (-3.0,-3.8):area('V21_bench_light',(7.30,y,3.30),(7.05,y,3.16),6,.3)
for x in (6.1,6.9):area('V21_bench_light',(x,-4.20,3.30),(x,-3.95,3.16),6,.3)
for x,y in ((5.93,-5.02),(7.66,-4.99),(1.95,-3.68)):
 box('plant_spot',(x+.10,y,3.43),(x+.14,y+.04,3.47),black,.004);area('V21_plant_light',(x+.12,y,3.47),(x,y,4.2),8,.09)
for n in added:
 o=bpy.data.objects[n];uv(o,.25 if o.active_material in (linen,taupe) else 1.4);o['reference']='terraco banco em L / barbecue client photos';o['status']='visual proposal; equipment and installation pending'
bpy.context.view_layer.update();after=pool_hash();assert before==after
views=[]
for ident,pos,aim,lens in [('terrace-overview',(7.6,-6.5,5.15),(4.5,-3.2,3.95),24),('outdoor-kitchen',(4.9,-4.6,4.7),(2.8,-2.85,4.1),30),('lounge',(4.9,-3.05,4.5),(7.05,-4.05,3.7),26),('grill-detail',(3.9,-4.0,4.6),(2.8,-2.85,4.2),42)]:
 d=bpy.data.cameras.new('V21_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room=ident,floor='Terrace',scene=s.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2));(O/'verification.json').write_text(json.dumps({'pool_before':before,'pool_after':after,'pool_objects':len(pool_names),'pool_unchanged':before==after,'counter_m':[2.34,.64,.905],'counter_to_pool_m':2.15381,'high_table':'omitted; work aisle + table + occupied stools + through passage cannot fit 2.15m','lounge_side':'left when exiting towards terrace, +X','status':'visual proposal'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v21 saved; pool unchanged',len(pool_names),'objects; new',len(added))
