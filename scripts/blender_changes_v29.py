"""v29 reversible furniture revision, reference-inspired bunk and roof-fit cabinetry."""
import bpy,bmesh,ast,math,json,random
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v29';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v27.blend'
target=R/'model/blender/Casa_Palma_Master_v29.blend';assert not target.exists()
added=[];removed=[];random.seed(29)
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V29_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)'))
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
t=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='uv'],type_ignores=[]),'<uv>','exec'))
archive=bpy.data.collections.new('V29_REPLACED');archive.use_fake_user=True
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o);removed.append(o.name)
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update();bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];fabric=bpy.data.materials['V21_outdoor_cream_chenille'];ivory=bpy.data.materials['V17_ivory_cotton'];lacquer=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado']
rust=mat('warm_curtain',(.38,.22,.12),.85);bronze=mat('satin_brass',(.28,.19,.08),.3,.72);dark=mat('recess',(.02,.018,.014),.5)
col=bpy.data.collections.new('V29_CHILDREN_BUNK');bpy.data.collections['V08_P0'].children.link(col)
for o in list(bpy.data.collections['V18_CHILDREN_REFERENCE'].objects):
 if o.name.startswith(('V18_bed_','V18_house_','V18_cot_','V18_accent_pillow','V18_terracotta_throw')):retire(o)
# Left wall x=5.20; bed length follows y. Right-hand stair at front when looking at bed.
x=5.205;X=6.24;y=.44;Y=2.48
box('bunk_back',(x,y,.04),(x+.024,Y,2.43),wood,.004)
for yy in (y,Y-.035):box('bunk_end',(x,yy,.04),(X,yy+.035,2.43),wood,.005)
for z in (.12,1.29):
 box('bunk_deck',(x+.024,y+.035,z),(X-.02,Y-.035,z+.045),wood,.004)
 cushion('bunk_mattress',(x+.055,y+.065,z+.045),(X-.055,Y-.065,z+.185),ivory)
 cushion('bunk_duvet',(x+.06,y+.08,z+.18),(X-.06,Y-.30,z+.225),fabric)
 cushion('bunk_pillow',(x+.10,Y-.53,z+.21),(X-.10,Y-.08,z+.39),ivory)
 # Perforated lattice guard as crossed timber strips: genuine open diamonds.
 low=z+.045;high=z+.36;front=X-.025;step=.075
 for slope in (-1,1):
  for k in range(-6,34):
   yy=y+k*step;pts=[]
   for zz in (low,high):pts.append((front,yy+slope*(zz-low),zz))
   a,b=Vector(pts[0]),Vector(pts[1]);lo=0.;hi=1.
   if b.y!=a.y:
    q=sorted(((y+.025-a.y)/(b.y-a.y),(Y-.025-a.y)/(b.y-a.y)));lo=max(0,q[0]);hi=min(1,q[1])
   if lo<hi:curve('diamond_lattice',[a.lerp(b,lo),a.lerp(b,hi)],.009,wood)
 for zz in (low,high):box('guard_rail',(front-.015,y+.02,zz-.018),(front+.015,Y-.02,zz+.018),wood,.003)
 # Two gathered curtains, physically pleated.
 for ya in (y+.05,Y-.34):
  vs=[];N=45
  for zz in (z+.37,z+1.04):
   for j in range(N):vs.append((X-.08+.022*math.sin(j*math.tau*5/(N-1)),ya+.28*j/(N-1),zz))
  o=mesh('bunk_curtain',vs,[(j,j+1,N+j+1,N+j) for j in range(N-1)],rust);o.modifiers.new('Textile thickness','SOLIDIFY').thickness=.002
 # Reading light and small bookshelf on back wall.
 lathe('globe',(x+.10,Y-.27,z+.76),[(.001,-.055),(.04,-.04),(.055,0),(.04,.04),(.001,.055)],ivory,32)
 box('book_shelf',(x+.025,y+.6,z+.65),(x+.17,y+1.14,z+.68),wood,.003)
 for k in range(3):box('book',(x+.04,y+.65+k*.14,z+.68),(x+.085,y+.76+k*.14,z+.89-k*.02),ivory,.002)
# Curved arch fascia: top reaches 2.43m beneath 2.5m ceiling.
vs=[];fs=[];cy=(y+Y)/2;radius=(Y-y)/2
for i in range(65):
 yy=y+(Y-y)*i/64;bottom=1.70+.69*math.sqrt(max(0,1-((yy-cy)/radius)**2));vs.extend([(X-.035,yy,bottom),(X-.035,yy,2.43)])
for i in range(64):fs.append((i*2,i*2+1,i*2+3,i*2+2))
o=mesh('arched_fascia',vs,fs,wood);o.modifiers.new('Joinery thickness','SOLIDIFY').thickness=.03
# Compact drawer stair lies on front end, within former bed-side free area.
for i in range(5):
 xx=x+i*.19;h=(i+1)*.267
 box('stair_drawer',(xx,-.10,.02),(xx+.19,.42,h),wood,.004)
 box('drawer_front',(xx+.19,-.085,.035),(xx+.203,.405,h-.018),wood,.002)
 curve('drawer_pull',[(xx+.208,.14,h-.075),(xx+.22,.14,h-.075)],.009,bronze)
box('stair_side',(x,-.12,.02),(X,.0,1.38),wood,.003)
# Archive only the lounge chair near stairs, not dining seating.
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
for o in list(bpy.data.collections['V19_LIVING_KITCHEN'].objects):
 if 'chair_' in o.name:
  a,b=bounds(o)
  if 8.3<(a[0]+b[0])/2<9.6 and 1.9<(a[1]+b[1])/2<3.1:retire(o)
col=bpy.data.collections.new('V29_KITCHEN_TOP_STORAGE');bpy.data.collections['V08_P1'].children.link(col)
def roof(y):return 5.8-abs(y-.888643619)/2.926999399-.025
def roofbox(name,x0,y0,x1,y1,z0,m):
 vs=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,roof(y0)),(x1,y0,roof(y0)),(x1,y1,roof(y1)),(x0,y1,roof(y1))]
 return mesh(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
for i in range(5):
 ya=.20+i*.519;yb=ya+.515
 # Split at ridge to follow both slopes exactly.
 cuts=sorted(set([ya,yb]+([.888643619] if ya<.888643619<yb else [])))
 for a,b in zip(cuts,cuts[1:]):
  roofbox('top_carcass',1.73,a,2.073,b,5.075,lacquer);roofbox('top_door',2.077,a+.002,2.097,b-.002,5.085,lacquer)
# Return on left wall y=-.498, over clear wall segment, below roof.
for i in range(2):
 xx=1.74+i*.69;roofbox('return_carcass',xx,-.48,xx+.685,-.14,4.90,lacquer)
 roofbox('return_door',xx+.003,-.139,xx+.682,-.119,4.91,lacquer)
col=bpy.data.collections.new('V29_HALL_RUGS');bpy.data.collections['V08_P0'].children.link(col)
def rug(name,x,y,X,Y):
 box(name,(x,y,.006),(X,Y,.014),fabric,.006)
 for j in range(300):
  xx=x+random.random()*(X-x);yy=y+random.random()*(Y-y);curve(name+'_pile',[(xx,yy,.014),(xx+.007,yy,.021),(xx+.014,yy,.014)],.0017,fabric)
rug('entry_rug',8.94,-1.90,9.61,-.66);rug('corridor_runner',4.28,-1.96,7.70,-1.36)
for name in added:
 o=bpy.data.objects[name]
 if o.type=='MESH' and o.active_material in (wood,fabric):uv(o,1.4 if o.active_material==wood else .25);o.data.uv_layers[-1].active_render=True
 o['status']='reference-inspired visual proposal, not fabrication-approved'
(O/'verification.json').write_text(json.dumps(dict(added=len(added),archived=removed,poliigon=pol,bunk_envelope=[[5.205,-.12,.02],[6.24,2.48,2.43]],notes=['Bunk construction, openings and guards require specialist validation; photo not a measured product','Kitchen top modules use existing roof equation with 25mm margin','Suite pending wall clarification']),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v29 stage one saved',len(added))
