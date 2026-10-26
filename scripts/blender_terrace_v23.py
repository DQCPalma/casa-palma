"""v23: remove sun lounge, connect raised planting behind L bench to pool."""
import bpy,bmesh,ast,json,hashlib,random,math
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v23';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v22.blend'
target=R/'model/blender/Casa_Palma_Master_v23.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];bpy.context.window.scene=s
pool=bpy.data.collections['V10_POOL_CLIENT_LAYOUT']
tree=ast.parse((R/'scripts/blender_terrace_v21.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='pool_hash'],type_ignores=[]),'<hash>','exec'));before=pool_hash()
col=bpy.data.collections.new('V23_CONTINUOUS_PLANTERS');bpy.data.collections['V08_P1'].children.link(col);added=[]
archive=bpy.data.collections.new('V23_REMOVED_SUNLOUNGE_AND_POTS');archive.use_fake_user=True
for o in list(s.objects):
 remove=o.name.startswith(('V22_chaise','V22_backrest','V22_head_pillow','V22_umbrella','V22_canopy_panel','V21_planter','V21_soil','V21_branch','V21_leaf','V21_plant_spot','V21_plant_light'))
 if remove:
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
# Shift the L seating inward by 20cm, preserving width/depth and making room for 24cm planting.
for o in list(s.objects):
 if o.name.startswith(('V21_bench','V21_scatter')):o.location.x-=.20
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V23_'")
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','curve','bounds')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='ell'],type_ignores=[]),'<helpers>','exec'))
stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];soil=bpy.data.materials['V09_soil'];leaf=bpy.data.materials['V19_olive_leaf'];wood=bpy.data.materials['V22_bark'] if 'V22_bark' in bpy.data.materials else bpy.data.materials['V19_black_metal']
# Three connected segments: east flank, return behind bench, short link to existing pool side.
segments=[('east',(7.74319,-5.09),(7.98319,-2.539)),('return',(5.48319,-5.09),(7.74319,-4.85)),('pool_link',(5.48319,-5.57),(5.72319,-5.09))]
for name,(x,y),(X,Y) in segments:
 box(name+'_block',(x,y,3.16),(X,Y,3.978),stone,.002)
 box(name+'_soil',(x+.025,y,3.978),(X-.025,Y,3.982),soil,.001) if name!='return' else box(name+'_soil',(x,y+.025,3.978),(X,Y-.025,3.982),soil,.001)
 if name!='return':
  for a,b in ((x,x+.025),(X-.025,X)):box(name+'_lip',(a,y,3.978),(b,Y,4.03),stone,.002)
 else:
  for a,b in ((y,y+.025),(Y-.025,Y)):box(name+'_lip',(x,a,3.978),(X,b,4.03),stone,.002)
# Dense, varied foliage rooted at the same visual soil datum as pool.
random.seed(23)
centers=[(7.86319,-4.96+i*.22) for i in range(11)]+[(5.60+i*.22,-4.97) for i in range(10)]+[(5.60319,-5.43)]
for x,y in centers:
 for k in range(8):
  a=random.random()*math.tau;h=random.uniform(.24,.43);dx=.10*math.cos(a);dy=.10*math.sin(a)
  curve('stem',[(x,y,3.982),(x+dx*.4,y+dy*.4,3.982+h*.6),(x+dx,y+dy,3.982+h)],.0016,wood)
  for j in range(12):
   t=(j+1)/13;center=Vector((x+dx*t,y+dy*t,3.982+h*t));rot=Matrix.Rotation(a+j*2.4,3,'Z')@Matrix.Rotation(random.uniform(-.7,.7),3,'Y');o=ell('leaf',center,(.040,.012,.003),leaf)
   for v in o.data.vertices:v.co=center+rot@(v.co-center)
# Low-power accents hidden in the channel, no new lights on access or barbecue wall.
for x,y in [(7.86,-3.1),(7.86,-4.4),(6.5,-4.97),(5.60,-5.35)]:
 d=bpy.data.lights.new('V23_plant_accent','POINT');d.energy=3;d.color=(1,.58,.25);d.shadow_soft_size=.05;o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(x,y,4.06)
bpy.context.view_layer.update();assert pool_hash()==before
views=[]
for ident,pos,aim,lens in [('lounge-planter',(4.5,-3.25,5.15),(6.95,-4.35,3.95),24),('pool-connection',(5.1,-6.0,5.8),(6.4,-4.3,3.9),25),('glass-side',(6.1,-5.05,5.1),(2.85,-3.9,4.1),24)]:
 d=bpy.data.cameras.new('V23_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room=ident,floor='Terrace',scene=s.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'verification.json').write_text(json.dumps(dict(pool_before=before,pool_after=pool_hash(),pool_unchanged=True,segments=segments,bench_shift_x_m=-.20,removed_sunlounger_umbrella=True,soil_z=3.982,coping_z=4.03,status='visual proposal; construction and planting depth pending'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('v23 saved; pool unchanged; connected planter path, access wall free')

