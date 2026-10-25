"""Resolve inherited terrace overlaps and add physical pool upholstery / planting."""
import bpy,bmesh,ast,math,random,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08';added=[];replaced=[];random.seed(8082)
sage=bpy.data.materials['V08_C_sage_textile'];linen=bpy.data.materials['V08_V05_C_Linho_areia'];stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];wood=bpy.data.materials['V08_C_walnut_furniture']
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V08_'"))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'<helpers>','exec'))
col=bpy.data.collections['V08_P1'];archive=bpy.data.collections['V08_ARCHIVE_SUPERSEDED']
for o in list(col.all_objects):
 if o.get('assembly') in ('P1_pergola','P1_terrace_bench','P1_plant_622') or any(s in o.name for s in ('P1_chair_578','P1_chair_585','P1_plant_622','terrace_plant_2','DETAIL_terrace_cushion')):
  archive.objects.link(o);unlink(o)
# Make daybed cushions supported foam upholstery rather than flat pillow skins.
box('POOL_daybed_back_support',(1.95,-7.80,4.03),(5.15,-7.70,4.58),stone,.012)
for i in range(3):
 box('POOL_daybed_boxing_'+str(i),(2.03+i*1.01,-7.71,4.03),(3.01+i*1.01,-7.12,4.11),linen,.028)
 for suffix in ('','_welt'):
  o=bpy.data.objects['V08_POOL_daybed_back_'+str(i)+suffix];o.location.z-=.12
for i in range(2):box('POOL_bench_boxing_'+str(i),(5.38+i*.81,-4.91,3.57),(6.16+i*.81,-4.34,3.65),linen,.025)
# Existing terrace programme is retained except superseded overlapping study furniture.
leafm=[mat('pool_leaf_'+str(i),c,.48) for i,c in enumerate([(.055,.12,.035),(.12,.19,.055),(.20,.25,.09)])]
stem=mat('pool_stems',(.18,.12,.05),.8)
box('POOL_planter_rear',(1.96,-7.91,3.16),(5.14,-7.81,4.08),stone,.008)
# Narrow planting strip, explicit visual proposal; not a horticultural construction detail.
for j in range(24):
 cx=2.0+j*.13;cy=-7.85;h=random.uniform(.55,1.15)
 curve('POOL_stem',[(cx,cy,4.08),(cx+.025,cy,4.08+h)],.004,stem)
 for k in range(9):
  zz=4.18+k*h/10;a=random.uniform(0,math.tau);L=random.uniform(.09,.19);w=L*.22;c=Vector((cx,cy,zz));d=Vector((math.cos(a),math.sin(a),.6));side=Vector((-math.sin(a),math.cos(a),0))*w
  vs=[tuple(c),tuple(c+d*L*.5+side),tuple(c+d*L),tuple(c+d*L*.5-side),tuple(c+d*L*.5+Vector((0,0,.025)))]
  mesh('POOL_leaf',vs,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],random.choice(leafm))
# Cleaner frontal viewpoints reveal the retaining panel and underwater step.
for name,pos,aim,lens in [('pool-reference',(6.45,-2.65,4.95),(3.6,-6.3,3.95),35),('pool-detail',(4.2,-3.65,4.65),(3.5,-6.05,3.65),32)]:
 o=bpy.data.objects['V08_CAM_'+name];o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
 v=json.loads((O/'views.json').read_text());row=next(vv for vv in v if vv['id']==name);row.update(position=pos,target=aim,lens=lens);(O/'views.json').write_text(json.dumps(v,indent=2))
(O/'refinement.json').write_text(json.dumps(dict(added=added,archived=replaced,reason='remove actual overlaps with revised pool'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Refined pool',len(added),'details; archived',len(replaced),'overlapping study elements')
