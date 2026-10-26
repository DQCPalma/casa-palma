"""v20: client P1 corrections and compact photo-led office. Non-destructive proposals."""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v20';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v19.blend'
target=R/'model/blender/Casa_Palma_Master_v20.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_P1'];bpy.context.window.scene=s;bpy.context.view_layer.update()
col=bpy.data.collections.new('V20_OFFICE_AND_CORRECTIONS');bpy.data.collections['V08_P1'].children.link(col);added=[];random.seed(20)
archive=bpy.data.collections.new('V20_REPLACED_OFFICE');archive.use_fake_user=True
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V20_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)')
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','beam','uv')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];boucle=bpy.data.materials['Poliigon_BoucleFabricBubbly_7827_4K'];linen=bpy.data.materials['V17_ivory_cotton'];taupe=bpy.data.materials['V17_Poliigon_chenille_taupe'];clay=bpy.data.materials['V19_warm_ceramic'];bronze=bpy.data.materials['V19_bronze_bowl'];black=bpy.data.materials['V19_black_metal'];leaf=bpy.data.materials['V19_olive_leaf'];stone=bpy.data.materials['V19_decorative_limestone'];led=bpy.data.materials['V19_warm_LED']
tree=ast.parse((R/'scripts/blender_living_v19.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('books','bowl')],type_ignores=[]),'<helpers>','exec'))
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
# Explicit white ceiling, never call material import on selected architectural geometry.
white=mat('ceiling_white',(.82,.82,.82),.85)
for o in s.objects:
 if 'ROOF_SLOPE' in o.name:o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(white)
# Recessed smaller sideboards: half width, unchanged depth, half depth inside nominated wall.
for o in list(bpy.data.collections['V19_LIVING_KITCHEN'].objects):
 lo,hi=bounds(o);cx=(lo[0]+hi[0])/2
 if lo[1]>3.27 and hi[1]<3.80 and 4<cx<8 and not 'curtain' in o.name:
  center=5.015 if cx<6 else 7.015
  if 'sideboard_' in o.name and not any(k in o.name for k in ('vase','branch','leaf')):
   o.matrix_world=Matrix.Translation((center,0,0))@Matrix.Diagonal((.5,1,1,1))@Matrix.Translation((-center,0,0))@o.matrix_world
  else:o.location.x+=(center-cx)*.5
  o.location.y+=.275
# Reversible Boolean cavities and exterior bump-outs, dimensions are client visual proposals.
wallmat=bpy.data.materials['V08_V05_A_Estuque_pintado']
for cx in (5.015,7.015):
 cutter=box('recess_cutter',(cx-.39,3.80,2.80),(cx+.39,4.075,3.62),white,0);cutter.display_type='WIRE';cutter.hide_render=True
 for o in list(s.objects):
  if o.type=='MESH' and o!=cutter and ('spandrel' in o.name.lower() or 'facade' in o.name.lower()):
   lo,hi=bounds(o)
   if lo[0]<cx<hi[0] and lo[1]>3.7 and hi[1]<4.1 and lo[2]<3.6:
    mod=o.modifiers.new('V20 reversible sideboard niche','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
 box('niche_back',(cx-.44,4.075,2.8),(cx+.44,4.175,3.67),wallmat)
 for x in (cx-.44,cx+.39):box('niche_return',(x,3.82,2.8),(x+.05,4.075,3.67),wallmat)
 box('niche_top',(cx-.44,3.82,3.62),(cx+.44,4.075,3.67),wallmat)
# Kitchen stone starts at the living-facing island edge X4.10 and covers kitchen to back wall.
floor=bpy.data.materials['V08_V05_A_Pedra_sinterizada_tipo_Neolith'].copy();floor.name='V20_kitchen_stone_floor'
box('kitchen_stone_field',(1.709,-.498,2.8003),(4.10,3.8156,2.803),floor,.0003)
# Old office furnishings and accessories within its inherited envelope are archived.
for o in list(s.objects):
 if o.type not in ('MESH','CURVE'):continue
 lo,hi=bounds(o)
 if o.name.startswith('V15_desk') or 'P1_office' in o.name or (o.name.startswith('V08_') and not any(k in o.name for k in ('CAD','P1_V','WINDOW','ROOF')) and lo[0]>8.3 and hi[0]<10.98 and lo[1]>-2.14 and hi[1]<-.35 and lo[2]>=2.8 and hi[2]<4.5):retire(o)
# Compact 1.20 x .55 desk at office window left of terrace; slab legs and rounded corners.
box('desk_top',(8.43,-1.98,3.50),(9.63,-1.43,3.56),wood,.018)
for x in (8.49,9.46):box('desk_slab_leg',(x,-1.94,2.8),(x+.10,-1.47,3.50),wood,.012)
# Padded swivel task chair facing window.
cushion('task_seat',(8.78,-1.13,3.20),(9.28,-.65,3.30),taupe)
cushion('task_back',(8.78,-.69,3.28),(9.28,-.58,3.76),taupe)
lathe('chair_column',(9.03,-.89,2.87),[(.035,0),(.035,.34)],black)
for i in range(5):
 a=i*math.tau/5;xx=9.03+.28*math.cos(a);yy=-.89+.28*math.sin(a);beam('chair_star',(9.03,-.89,2.93),(xx,yy,2.86),.022,black);ell('caster',(xx,yy,2.84),(.035,.025,.04),black)
# Sideboard on east wall; separate narrow doors.
box('office_sideboard',(10.61,-1.92,2.86),(10.95,-.68,3.55),wood,.008)
box('office_plinth',(10.66,-1.88,2.8),(10.92,-.72,2.87),wood,.004)
for y in (-1.91,-1.50,-1.09):box('office_door',(10.59,y,2.89),(10.61,y+.40,3.53),wood,.003)
# Wall shelves above sideboard, sized below the low roof.
for z in (3.95,4.38):
 box('office_shelf',(10.69,-1.86,z),(10.95,-.74,z+.035),wood,.005)
 box('shelf_LED',(10.71,-1.83,z-.006),(10.72,-.77,z),led,.001)
# Small boucle lounge chair at east end, outside desk chair envelope.
box('lounge_base',(10.01,-.90,2.84),(10.59,-.29,3.04),wood,.06)
cushion('lounge_seat',(9.99,-.91,3.01),(10.61,-.28,3.26),boucle)
box('lounge_back',(10.47,-.95,3.06),(10.66,-.24,3.64),boucle,.09)
for y in (-.97,-.31):box('lounge_arm',(10.01,y,3.02),(10.55,y+.12,3.44),boucle,.055)
# Rug with physical loop pile, below compact working area.
box('office_rug',(8.37,-2.0,2.803),(9.56,-.38,2.812),linen,.01)
cv=bpy.data.curves.new('V20_rug_loops','CURVE');cv.dimensions='3D';cv.bevel_depth=.0018;cv.bevel_resolution=1;cv.materials.append(linen)
for i in range(65):
 for j in range(90):
  x=8.39+i*.0177;y=-1.98+j*.0175;sp=cv.splines.new('POLY');sp.points.add(3)
  for p,v in zip(sp.points,[(x,y,2.813),(x+.004,y+.004,2.820),(x+.009,y+.008,2.821),(x+.014,y+.013,2.813)]):p.co=(*v,1)
o=bpy.data.objects.new('V20_rug_loops',cv);col.objects.link(o)
# Books and ceramic objects.
books((8.53,-1.87,3.56));books((10.66,-1.78,3.55));bowl('desk_bowl',(9.48,-1.70,3.56),.075)
box('notebook',(8.98,-1.84,3.56),(9.23,-1.65,3.575),linen,.003)
lathe('pen_cup',(9.40,-1.88,3.56),[(.035,0),(.035,.09),(.03,.09),(.03,.008)],clay)
for k in range(3):curve('pen',[(9.39+k*.009,-1.88,3.58),(9.395+k*.009,-1.875,3.70)],.002,wood)
def plant(cx,cy,z,h=.25):
 lathe('ceramic_vase',(cx,cy,z),[(0,0),(.06,0),(.09,.07),(.065,h*.7),(.035,h),(.03,h),(.03,h*.85)],clay)
 for k in range(9):
  a=k*2.4;dx=.17*math.cos(a);dy=.14*math.sin(a);top=z+h+.14+random.random()*.16
  curve('twig',[(cx,cy,z+h*.7),(cx+dx*.5,cy+dy*.5,top-.09),(cx+dx,cy+dy,top)],.0014,wood)
  for j in range(7):
   t=j/7;xx=cx+dx*t;yy=cy+dy*t;zz=z+h*.9+(top-z-h*.9)*t
   o=ell('leaf',(xx+.025*(-1)**j,yy,zz),(.033,.009,.003),leaf);o.rotation_euler=(random.uniform(-.6,.6),random.uniform(-.5,.5),a+j)
plant(10.78,-.88,3.55,.20);plant(10.81,-1.02,4.415,.12)
for z in (3.985,4.415):
 books((10.69,-1.76,z));bowl('shelf_bowl',(10.80,-1.25,z),.07)
# Ceramic table lamp and black linear suspended task light.
lathe('lamp_base',(10.78,-1.39,3.55),[(0,0),(.06,0),(.08,.08),(.04,.16),(0,.16)],clay)
lathe('lamp_shade',(10.78,-1.39,3.71),[(.12,0),(.10,.18),(.095,.18),(.115,0)],linen)
box('office_pendant',(8.51,-1.65,4.40),(9.55,-1.62,4.435),black,.003)
box('office_diffuser',(8.53,-1.645,4.398),(9.53,-1.625,4.40),led,.001)
for x in (8.60,9.46):curve('office_cable',[(x,-1.635,4.435),(x,-1.635,4.89)],.0012,black)
# Framed geometric relief on actual east wall, clear of shelves.
box('office_art_frame',(10.925,-.56,3.72),(10.96,.04,4.47),wood,.004)
box('office_art_canvas',(10.921,-.54,3.74),(10.925,.02,4.45),linen,.001)
for k in range(4):curve('art_relief',[(10.916,-.51+j*.009,3.80+k*.145+.027*math.sin(j*.17+k)) for j in range(55)],.0015,clay)
for name in added:
 o=bpy.data.objects[name];uv(o,.6 if o.active_material==boucle else 1.4);o['source_reference']='escritorio.png';o['status']='visual proposal; adapted to CAD'
views=[]
for ident,loc,aim,lens in [('office-wide',(7.75,.55,4.22),(9.65,-1.10,3.67),25),('office-detail',(9.6,.20,4.18),(9.02,-1.6,3.55),29),('office-decor',(9.1,-.1,4.25),(10.76,-1.1,3.95),32),('living-corrected',(9.3,-.85,4.28),(6.5,1.7,3.6),22),('kitchen-stone',(5.8,.1,4.35),(2.6,1.7,3.4),24)]:
 d=bpy.data.cameras.new('V20_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room=ident,floor='P1',scene=s.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'verification.json').write_text(json.dumps({'sideboard_width_m':.75,'recess_m':.25,'recess_status':'client visual intention; exterior wall detail pending','kitchen_stone_boundary_x':4.10,'office_desk_m':[1.20,.55,.76],'ceiling':'both slopes white','status':'preview; not fabrication approved'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v20 saved',len(added))
