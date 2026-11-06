import bpy,bmesh,ast,json,math,random
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v34';O.mkdir(exist_ok=True);added=[];random.seed(34)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v33.blend'
t=ast.parse((R/'scripts/blender_build_v07.py').read_text(encoding='utf-8').replace("'V07_'","'V34_'"));exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','mat','bounds','curve','lathe')],type_ignores=[]),'<helpers>','exec'))
archive=bpy.data.collections.new('V34_ARCHIVE');archive.use_fake_user=True
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
def shift(o,d):o.matrix_world=Matrix.Translation(d)@o.matrix_world
stone=bpy.data.materials['V22_greige_limestone'];metal=bpy.data.materials['V19_black_metal'];clay=bpy.data.materials['V19_warm_ceramic'];leaf=bpy.data.materials['V19_olive_leaf'];soil=mat('soil',(.035,.025,.015),.95);petal=mat('flower_cream',(.85,.78,.60),.75)
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update();col=bpy.data.collections.new('V34_P1');bpy.data.collections['V08_P1'].children.link(col)
center=(-.048+2.641)/2
for name in ['V08_N0380_P1_TV','V08_N0381_P1_TV','V32_TV_pedestal','V32_TV_foot']:
 o=bpy.data.objects[name];lo,hi=bounds(o);shift(o,(0,center-(lo[1]+hi[1])/2,0))
for o in list(bpy.context.scene.objects):
 if o.name.startswith(('V19_art_frame','V19_art_relief','V19_art_lines')):shift(o,(0,center-1.1,0))
for o in list(bpy.context.scene.objects):
 if not o.name.startswith('V22_'):continue
 if o.type in ('MESH','CURVE'):lo,hi=bounds(o);c=(Vector(lo)+Vector(hi))/2
 else:c=o.location
 if abs(c.x-5.44)<.2 and abs(c.y+4.04)<.2 and 3.15<c.z<3.8:shift(o,(-.08,-1.16,0))
# Replace the threshold strip by extension of the terrace slab and same stone finish.
retire(bpy.data.objects['V08_THRESHOLD_LANDING'])
o=bpy.data.objects['V08_CAD_P1_TERRACE_ENVELOPE'];o.data=o.data.copy()
for v in o.data.vertices:
 w=o.matrix_world@v.co
 if abs(w.y+2.53835578)<.004:w.y=-2.33835578;v.co=o.matrix_world.inverted()@w
box('terrace_stone_connection',(4.15,-2.539,3.155),(7.93,-2.33835578,3.16),stone,.001)
# Finish the existing steps in the same terrace stone; do not alter heights.
for i in range(1,4):
 o=bpy.data.objects['V08_TERRACE_STEP_'+str(i)];o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(stone)
# Plants: authored stems, bent leaves and petal meshes; no photo textures.
def foliage(x,y,z,h=.5,flowers=False):
 for k in range(9):
  a=random.random()*math.tau;rad=random.uniform(.025,.13);top=Vector((x+rad*math.cos(a),y+rad*math.sin(a),z+h*random.uniform(.6,1)))
  curve('stem',[(x,y,z),((x+top.x)/2,(y+top.y)/2,z+h*.45),top],.0025,leaf)
  for j in range(4):
   c=Vector((x,y,z)).lerp(top,.25+j*.17);ang=a+j*2.4;u=Vector((math.cos(ang),math.sin(ang),.25))*.085;v=Vector((-math.sin(ang),math.cos(ang),0))*.025
   mesh('leaf',[c,c+u*.5+v,c+u,c+u*.5-v,c+u*.5+Vector((0,0,.012))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],leaf)
  if flowers:
   for j in range(5):
    a=j*math.tau/5;u=Vector((math.cos(a),math.sin(a),.12))*.025;v=Vector((-math.sin(a),math.cos(a),0))*.012
    mesh('flower',[top,top+u+v,top+u*1.6,top+u-v],[(0,1,2,3)],petal)
def planter(x0,x1,y0,y1,z0,z1):
 for lo,hi in [((x0,y0,z0),(x1,y1,z0+.05)),((x0,y0,z0),(x0+.045,y1,z1)),((x1-.045,y0,z0),(x1,y1,z1)),((x0,y0,z0),(x1,y0+.045,z1)),((x0,y1-.045,z0),(x1,y1,z1))]:box('planter',lo,hi,stone,.006)
 box('soil',(x0+.045,y0+.045,z1-.07),(x1-.045,y1-.045,z1-.055),soil,.001)
 for i in range(max(2,int((x1-x0)/.18))):foliage(x0+.12+i*((x1-x0-.24)/max(1,int((x1-x0)/.18)-1)),(y0+y1)/2,z1-.055,.30,True)
# Kitchen flower box: CAD width; .65m projection from CAD VIF/VIS band, attached to revised facade.
planter(1.709190447,3.875190447,3.966,4.616,3.45,3.84)
for o in col.objects:
 if o.name.startswith('V34_planter'):o['source']='P1_V06 / CAD 9FB3555C, 9FB35681, 9FB35688; facade relocated v08';o['vertical_status']='working_assumption'
# P0 exact plan outlines, three balconies and narrow flower bed.
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update();col=bpy.data.collections.new('V34_P0_BALCONIES');bpy.data.collections['V08_P0'].children.link(col)
rows=json.loads((O/'cad-exterior-P0.json').read_text(encoding='utf-8'));measures=[]
for handle in ['8CD132','8CD134','8CD136']:
 row=next(r for r in rows if r['handle']==handle);ps=row['points'];x=min(p[0] for p in ps);X=max(p[0] for p in ps);y=min(p[1] for p in ps);Y=max(p[1] for p in ps)
 o=box('balcony_slab_'+handle,(x,y,-.20),(X,Y,-.04),stone,.006);o['source_handle']=handle;o['height_status']='slab/guard heights provisional';measures.append(dict(handle=handle,width=X-x,projection=Y-y))
 # Slim bronze/black vertical guard on three exposed edges, no new opening edits.
 for p,q in [((x+.025,y,.99),(x+.025,Y-.025,.99)),((x+.025,Y-.025,.99),(X-.025,Y-.025,.99)),((X-.025,Y-.025,.99),(X-.025,y,.99))]:
  curve('balcony_top_rail',[p,q],.018,metal);length=(Vector(q)-Vector(p)).length
  for j in range(int(length/.10)+1):
   c=Vector(p).lerp(Vector(q),j/max(1,int(length/.10)));curve('balcony_baluster',[(c.x,c.y,-.04),(c.x,c.y,.99)],.006,metal)
 lathe('balcony_pot',(x+.25,Y-.25,-.04),[(0,0),(.13,0),(.18,.30),(.17,.34),(.145,.34),(.14,.29)],clay)
 foliage(x+.25,Y-.25,.25,.65)
planter(10.22019082,11.12019082,3.472,4.5689,-.15,.65)
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None;pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True))
# Stone geometry flat shaded; foliage has bent faces.
for o in bpy.data.objects:
 if o.name.startswith('V34_') and o.type=='MESH' and any(k in o.name for k in ['slab','planter','connection']):
  for p in o.data.polygons:p.use_smooth=False
views=[]
def camera(id,room,scene,pos,target,lens=28):
 d=bpy.data.cameras.new('V34_CAM_'+id);o=bpy.data.objects.new(d.name,d);bpy.data.scenes[scene].collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=id,room=room,floor='P0' if scene.endswith('P0') else 'P1',scene=scene,camera=o.name))
camera('balconies','Varandas Piso 0','CP_V08_P0',(8,10,3.1),(7.6,3.5,1),25)
camera('balcony-detail','Varanda — detalhe','CP_V08_P0',(5.6,6.2,1.8),(5.05,3.8,.6),28)
camera('kitchen-planter','Floreira da cozinha','CP_V08_P1',(4.8,7.3,5.2),(2.75,4.1,3.9),32)
camera('terrace-joint','Encontro terraço / duplex','CP_V08_P1',(8.3,-4.7,5.5),(6,-2.35,3.15),25)
camera('lantern','Lanterna junto ao muro','CP_V08_P1',(6.15,-3.5,4.4),(5.36,-5.2,3.5),30)
views.append(dict(id='living',room='TV e quadro centrados',floor='P1',scene='CP_V08_P1',camera='V32_CAM_living-4'))
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8');(O/'verification.json').write_text(json.dumps(dict(balconies=measures,tv_center_y=center,poliigon=pol,balcony_heights='working_assumption',kitchen_planter_height='working_assumption',lantern_center=[5.36,-5.2],terrace_front_y=-2.33835578),indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v34.blend'),compress=True)
