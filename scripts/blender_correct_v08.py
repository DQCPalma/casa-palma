"""Reversible client corrections, 24 October. Run once on live v07; originals retained."""
import bpy,bmesh,json,math,ast,random
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v08.blend'
assert not target.exists(), 'Use explicit refinement on an existing v08'
assert 'v07' in Path(bpy.data.filepath).name
# Prefix only: never change opening IDs such as P1_V06.
for blocks in (bpy.data.objects,bpy.data.collections,bpy.data.materials):
 for d in blocks:
  if d.name.startswith('V07_'):d.name='V08_'+d.name[4:]
for s in bpy.data.scenes:
 if 'V07' in s.name:s.name=s.name.replace('V07','V08')
added=[];replaced=[];random.seed(808)
sage=bpy.data.materials['V08_C_sage_textile']
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V08_'"))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'<authored helpers>','exec'))
col=bpy.data.collections['V08_P1']
archive=bpy.data.collections.new('V08_ARCHIVE_SUPERSEDED');archive.use_fake_user=True
def archive_object(o):
 archive.objects.link(o)
 for c in list(o.users_collection):
  if c!=archive:c.objects.unlink(o)
 replaced.append(o.name)
YBACK=3.89064301882;YFRONT=-2.03835578;INNER=YBACK-.075;MID=(INNER+YFRONT)/2;Z0=2.8
def roofheight(y):return Z0+2+1-abs(y-MID)/((INNER-YFRONT)/2)
# Roof datum now at interior face, not distant slab envelope. Ridge remains provisional 3 m.
for o in bpy.data.collections['V08_ROOF_PARAMETRIC'].objects:
 if 'SLOPE' in o.name:
  for v in o.data.vertices:
   p=o.matrix_world@v.co
   if abs(p.y-1.2392379)<.001:p.y=MID
   p.z=roofheight(p.y);v.co=o.matrix_world.inverted()@p
  o['eaves_datum']='2m above living floor at interior facade faces';o['ridge_status']='3m working assumption'
 elif 'TECHNICAL' in o.name:o.location.y+=MID-1.2392379
for o in list(col.all_objects):
 if o.type!='MESH':continue
 if o.get('kind') in ('wall','facade_post'):
  for v in o.data.vertices:
   p=o.matrix_world@v.co
   if p.z>4.79:p.z=roofheight(p.y);v.co=o.matrix_world.inverted()@p
  o['v08_height_source']='client eaves 2m, provisional ridge 3m'
 # Align complete glazing assemblies without altering width or unresolved height yet.
 if o.get('opening_id') in ('P1_V06','P1_V07','P1_V10','P1_V12','P1_V13'):
  old=float(o.get('facade_plane_y',YBACK));o.location.y+=YBACK-old;o['facade_plane_y']=YBACK
  if 'lintel' in o.name:
   for v in o.data.vertices:
    p=o.matrix_world@v.co
    if p.z>4.79:p.z=roofheight(p.y);v.co=o.matrix_world.inverted()@p
 # Posts now flush with 150 mm infill. This is client-directed facade reinterpretation.
 if o.get('kind')=='facade_post' and bounds(o)[0][1]>3:
  lo,hi=bounds(o)
  for v in o.data.vertices:
   p=o.matrix_world@v.co;p.y=YBACK-.075+(p.y-lo[1])/(hi[1]-lo[1])*.15
   if p.z>4.79:p.z=roofheight(p.y)
   v.co=o.matrix_world.inverted()@p
  o['plan_override']='client 2026-10-24 continuous facade; original in v07'
# Pool is replaced, not overlaid. Nominal water 3 x 2 x .72 m.
for o in list(col.all_objects):
 if o.name.startswith('V08_POOL_'):archive_object(o)
stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia']
linen=bpy.data.materials['V08_V05_C_Linho_areia'];wood=bpy.data.materials['V08_C_walnut_furniture']
metal=mat('pool_brushed_bronze',(.18,.14,.09),.28,.85)
glass=mat('pool_clear_panel',(.98,.99,1),.035);p=glass.node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.49
water=mat('pool_water_clear',(.94,.99,1),.035);p=water.node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.333
nt=water.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=3;b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.23;b.inputs['Distance'].default_value=.014;nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
absorb=nt.nodes.new('ShaderNodeVolumeAbsorption');absorb.inputs['Color'].default_value=(.22,.73,.8,1);absorb.inputs['Density'].default_value=.12;nt.links.new(absorb.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
x=2.05;y=-6.98;z=3.26;top=z+.77;front=y+2
box('POOL_base',(x-.1,y-.1,z-.1),(x+3.1,front+.1,z),stone,.008)
box('POOL_back',(x-.1,y-.1,z),(x+3.1,y,top),stone,.008)
box('POOL_left',(x-.1,y,z),(x,front,top),stone,.008)
box('POOL_right',(x+3,y,z),(x+3.1,front,top),stone,.008)
box('POOL_front_plinth',(x-.1,front,z),(x+3.1,front+.1,z+.18),stone,.008)
box('POOL_water',(x+.001,y+.001,z+.001),(x+2.999,front-.001,z+.72),water,.001)
panel=box('POOL_retaining_glass',(x,front+.018,z+.18),(x+3,front+.05,top),glass,.002)
panel['engineering']='Visual proposal only: panel specification, anchoring, waterproofing and structural sizing NOT designed'
for xx in (x,x+3-.025):box('POOL_panel_side_channel',(xx,front+.01,z+.16),(xx+.025,front+.065,top+.012),metal,.003)
box('POOL_panel_base_channel',(x,front+.008,z+.16),(x+3,front+.068,z+.205),metal,.003)
box('POOL_panel_top_trim',(x,front+.017,top-.008),(x+3,front+.05,top+.008),metal,.002)
# Right-side submerged lounging step and access treads.
box('POOL_submerged_bench',(x+2.42,y,z),(x+3,front-.35,z+.36),stone,.008)
for i in range(3):box('POOL_tread_'+str(i),(x+2.42,front-.35-i*.28,z),(x+3,front-i*.28,z+.54-i*.18),stone,.008)
# Rear raised daybed fits narrow branch of the L. Side lounge is moved to the wider return.
box('POOL_rear_daybed_plinth',(1.95,-7.76,3.16),(5.15,-7.08,top),stone,.012)
for i in range(3):
 cushion('POOL_daybed_seat_'+str(i),(2.03+i*1.01,-7.71,top),(3.01+i*1.01,-7.12,top+.13),linen)
 cushion('POOL_daybed_back_'+str(i),(2.12+i*.99,-7.73,top+.13),(2.75+i*.99,-7.57,top+.57),linen if i!=1 else sage)
box('POOL_integrated_seat_base',(5.22,-5.10,3.16),(7.15,-4.27,3.57),stone,.015)
box('POOL_integrated_seat_back',(5.22,-5.10,3.57),(7.15,-4.94,4.03),stone,.015)
for xx in (5.22,7.02):box('POOL_integrated_seat_arm',(xx,-4.94,3.57),(xx+.13,-4.27,4.03),stone,.012)
for i in range(2):
 cushion('POOL_bench_seat_'+str(i),(5.38+i*.81,-4.91,3.57),(6.16+i*.81,-4.34,3.71),linen)
 cushion('POOL_bench_back_'+str(i),(5.40+i*.79,-4.92,3.72),(6.12+i*.79,-4.76,4.12),linen)
# Authored fittings: skimmer inset, round underwater lenses, narrow coping joints.
dark=mat('pool_skimmer_shadow',(.07,.08,.075),.45)
box('POOL_skimmer_recess',(4.65,-6.991,3.78),(4.94,-6.975,3.94),dark,.009)
for i in range(3):
 o=lathe('POOL_light_'+str(i),(0,0,0),[(0,0),(.049,0),(.055,.006),(.049,.012),(0,.012)],glass)
 o.rotation_euler.y=math.pi/2;o.location=(4.468,-6.62+i*.6,3.49)
for i in range(1,6):box('POOL_front_joint_'+str(i),(x+i*.5-.001,front+.1,z-.1),(x+i*.5+.001,front+.101,z+.18),metal,0)
for o in col.objects:
 if o.name.startswith('V08_POOL_'):o['assembly']='pool_reference_20261024';o['status']='visual_proposal_not_structural_design';o['reference']='assets/pool/reference/projecto piscina.png'
views=json.loads((R/'model/visual-v07/views.json').read_text(encoding='utf-8'))
for v in views:v['scene']=v['scene'].replace('V07','V08');v['camera']='V08_'+v['camera'][4:]
def camera(id,pos,aim,lens):
 d=bpy.data.cameras.new('V08_CAM_'+id);o=bpy.data.objects.new(d.name,d);bpy.data.scenes['CP_V08_TERRACE_DUSK'].collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.05
 views.append(dict(id=id,room='Terraco e piscina',floor='Terrace',scene='CP_V08_TERRACE_DUSK',camera=o.name,position=pos,target=aim,lens=lens,status='preview',limitations=['Pool assembly visual proposal; structure and circulation unvalidated']))
camera('pool-reference',(7.8,-2.8,5.4),(3.9,-6.1,3.75),33)
camera('pool-detail',(5.7,-3.9,4.6),(3.55,-6.1,3.7),38)
(O/'views.json').write_text(json.dumps(views,indent=2),encoding='utf-8')
report=dict(eaves=dict(front_y=YFRONT,back_y=INNER,front_height=roofheight(YFRONT)-Z0,back_height=roofheight(INNER)-Z0,ridge_height=3,ridge_status='working_assumption'),facade_plane_y=YBACK,pool_water_nominal=[3,2,.72],pool_translation=[0,.7,0],pool_footprint_status='inside provisional L envelope; circulation pending',window_width_conflict='Resolved 2026-10-25: retain CAD widths and equalize height/sill',added=added,archived=replaced)
(O/'corrections.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(target))
print('v08 saved',len(added),'new objects; pool and roof corrected; CAD widths retained by client confirmation')
