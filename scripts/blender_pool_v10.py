"""Single sitting step, level deck, authored chaise and dense planting.
Run once on v09. Rear chaise fit is deliberately a separate decision.
"""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v10';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v10.blend'
assert not target.exists()
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v09.blend'
added=[];replaced=[];random.seed(1010)
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V10_'"))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
col=bpy.data.collections['V09_POOL_CLIENT_LAYOUT'];col.name='V10_POOL_CLIENT_LAYOUT'
archive=bpy.data.collections.new('V10_REPLACED');archive.use_fake_user=True
for o in list(col.all_objects):
 if any(k in o.name for k in ('lateral_','seat_pad','upper_pad','rear_pad','plant_stem','POOL_leaf')):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o);replaced.append(o.name)
stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];linen=bpy.data.materials['V08_V05_C_Linho_areia'];wood=bpy.data.materials['V08_C_walnut_furniture'];metal=bpy.data.materials['V08_pool_brushed_bronze']
L=1.60319;B=-7.93381;F=B+2.60;Z=3.16;top=4.03;right0=L+.24;right1=right0+1
box('POOL_sitting_step',(right0,F-.45,Z),(right1,F,Z+.45),stone,.008)
box('POOL_level_lateral_deck',(right0,B+.20,Z),(right1,F-.45,top),stone,.008)
def chaise(name,cx,cy,angle=0):
 """1.85m projected length, 0.70m width, reclined back; no loose pillows."""
 start=len(added)
 # Local coordinates x across, y along; feet towards positive y.
 for xx in (-.32,.285):box(name+'_rail',(xx,-.88,.15),(xx+.035,.88,.205),wood,.006)
 for yy in (-.72,.65):
  for xx in (-.31,.27):box(name+'_leg',(xx,yy,0),(xx+.04,yy+.045,.18),wood,.004)
 for i in range(15):
  yy=-.31+i*.08;box(name+'_slat',(-.32,yy,.20),(.32,yy+.06,.224),wood,.003)
 # Fixed seat mattress, softer rounded edges, no oversized gathered waves.
 seat=box(name+'_seat_mattress',(-.35,-.30,.227),(.35,.925,.29),linen,.028)
 # Reclining back rises toward rear, all slats and pad transformed together.
 backnames=[];st=len(added)
 for i in range(7):box(name+'_back_slat',(-.32,i*.083,.0),(.32,i*.083+.062,.025),wood,.003)
 box(name+'_back_pad',(-.35,-.025,.027),(.35,.57,.09),linen,.028)
 from mathutils import Matrix
 local=Matrix.Translation((0,-.30,.227))@Matrix.Rotation(math.radians(145),4,'X')
 for n in added[st:]:bpy.data.objects[n].matrix_world=local@bpy.data.objects[n].matrix_world
 for xx in (-.34,.34):
  o=lathe(name+'_hinge',(0,0,0),[(0,0),(.023,0),(.023,.012),(0,.012)],metal,32);o.rotation_euler.y=math.pi/2;o.location=(xx,-.30,.22)
 transform=Matrix.Translation((cx,cy,top))@Matrix.Rotation(angle,4,'Z')
 for n in added[start:]:
  o=bpy.data.objects[n];o.matrix_world=transform@o.matrix_world;o['assembly']=name;o['status']='authored furniture design proposal'
 return added[start:]
chaise('POOL_chaise_right',(right0+right1)/2,(B+.20+F-.45)/2)
# Client wall height measured above terrace floor, not above the pool coping.
wall=box('POOL_rear_wall_250',(L,B-.10,Z),(L+3.88,B,Z+2.50),stone,.004);wall['height_datum']='2.50m above terrace floor; client intent'
greens=[mat('leaf_'+str(i),c,.48) for i,c in enumerate([(.055,.12,.025),(.10,.19,.045),(.16,.23,.065),(.035,.075,.018)])]
stemmat=mat('stem',(.08,.065,.028),.8)
def planting(name,x0,x1,y0,y1,z0,zt,count):
 vs=[];fs=[];mi=[]
 for j in range(count):
  x=random.uniform(x0,x1);y=random.uniform(y0,y1);h=zt-z0-random.uniform(0,.08)
  lean=random.uniform(-.035,.035)
  curve(name+'_stem',[(x,y,z0),(x+lean,y,z0+h*.55),(x,y,z0+h)],.0023,stemmat)
  for level in range(14):
   zz=z0+h*(.10+.86*level/13)
   for whorl in range(3):
    a=level*2.4+whorl*math.tau/3+random.uniform(-.2,.2);length=random.uniform(.055,.12);width=length*.28
    d=Vector((math.cos(a),math.sin(a),.20));side=Vector((-math.sin(a),math.cos(a),0));base=Vector((x+lean*math.sin(level/13*math.pi),y,zz));off=len(vs)
    for k in range(7):
     u=k/6;mid=base+d*length*u+Vector((0,0,.025*math.sin(math.pi*u)))
     for v in (-1,0,1):vs.append(tuple(mid+side*(width*math.sin(math.pi*u)*v)+Vector((0,0,-.008*abs(v)*math.sin(math.pi*u)))))
    color=random.randrange(len(greens))
    for k in range(6):
     for q in range(2):aa=off+k*3+q;fs.append((aa,aa+1,aa+4,aa+3));mi.append(color)
 o=mesh(name+'_foliage',vs,fs,greens[0])
 for m in greens[1:]:o.data.materials.append(m)
 for p,idx in zip(o.data.polygons,mi):p.material_index=idx
 o['target_top_z']=zt;o['planting_status']='visual density; species, root volume and irrigation pending'
planting('POOL_left_planting',L+3.88-.20,L+3.88-.04,B+.15,F-.07,Z+.31,top+.20,65)
planting('POOL_right_planting',L+.04,L+.20,B+.15,F-.07,Z+.31,top+.20,65)
planting('POOL_rear_planting',L+.08,L+3.80,B+.04,B+.16,top+.118,Z+2.50,115)
# Copy camera views into a fresh review scene, retaining old file for comparison.
s=bpy.data.scenes['CP_V09_POOL_REVIEW'];s.name='CP_V10_POOL_REVIEW';s.camera=bpy.data.objects['V09_CAM_pool-front']
views=json.loads((R/'model/visual-v09/views.json').read_text())
views=[v for v in views if v['id'].startswith('pool-')]
for v in views:v['scene']=s.name
(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'geometry.json').write_text(json.dumps(dict(seat_height=.45,seat_depth=.45,level_deck_z=top,side_plant_top_above_coping=.20,wall_height_above_terrace=2.50,rear_chaise='pending fit decision: 40cm strip cannot support 70cm chaise without change',pool_dimensions_unchanged=True,vertical_status='seat/platform visual proposals; not access compliance validation',archived=len(replaced),added=len(added)),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('v10 saved; single sitting step, right chaise, dense tall planting; rear chaise pending fit decision')
