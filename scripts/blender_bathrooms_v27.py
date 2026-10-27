"""Reference-led bathroom detailing; existing fixture centres and builder categories retained."""
import bpy,bmesh,ast,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v27';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v26.blend'
target=R/'model/blender/Casa_Palma_Master_v27.blend';assert not target.exists()
added=[];replaced=[];random.seed(27)
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V27_'")
t=ast.parse(src);exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
t=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='uv'],type_ignores=[]),'<uv>','exec'))
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7442,size='4K',do_apply=False,reuse_material=True))
fabric=bpy.data.materials['V21_outdoor_cream_chenille'].copy();fabric.name='V27_cotton_cream'
stone=bpy.data.materials['V08_V05_A_Pedra_sinterizada_tipo_Neolith'];lacquer=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];chrome=bpy.data.materials['V08_A_chrome_fittings'];mirror=bpy.data.materials['V08_A_mirror'];white=bpy.data.materials['V08_A_sanitary_porcelain']
wood=next(m for m in bpy.data.materials if 'WoodVeneerOak_7760' in m.name)
clay=mat('warm_ceramic',(.54,.44,.31),.38);wicker=mat('woven_fibre',(.36,.23,.11),.8);leaf=mat('olive_leaf',(.12,.18,.05),.55)
glass=mat('shower_glass',(.95,.98,1),.025);p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.45
archive=bpy.data.collections.new('V27_REPLACED_BATHROOM_DETAILS');archive.use_fake_user=True
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o);replaced.append(o.name)
def lamp(name,pos,target,power,size):
 d=bpy.data.lights.new('V27_'+name,'AREA');d.energy=power;d.shape='RECTANGLE';d.size=size;d.size_y=.10;d.color=(1,.79,.56)
 o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();added.append(o.name)
def vase(x,y,z):
 lathe('vase',(x,y,z),[(.001,0),(.055,0),(.075,.05),(.068,.12),(.035,.16),(.029,.16),(.03,.145)],clay)
 for j in range(7):
  a=j*2.4;end=Vector((x+.13*math.cos(a),y+.13*math.sin(a),z+.30+random.random()*.16));base=Vector((x,y,z+.12));curve('stem',[base,base.lerp(end,.5),end],.0015,wicker)
  for k in range(3,9):
   c=base.lerp(end,k/9);dx=.025*math.cos(a+1.1*k);dy=.025*math.sin(a+1.1*k)
   mesh('leaf',[c,c+Vector((dx,dy,.025)),c+Vector((dx*1.8,dy*1.8,.012)),c+Vector((dx,dy,-.005))],[(0,1,2,3)],leaf)
def bottle(x,y,z):
 lathe('soap_dispenser',(x,y,z),[(.001,0),(.032,0),(.035,.02),(.034,.11),(.018,.13),(.012,.13),(.012,.145)],clay)
 curve('pump',[(x,y,z+.14),(x,y,z+.165),(x,y+.045,z+.165)],.005,chrome)
def basket(x,y,z,w=.25,d=.23):
 box('basket_contents',(x+.015,y+.015,z+.01),(x+w-.015,y+d-.015,z+.10),fabric,.015)
 for k in range(14):
  zz=z+.008+k*.009;pts=[]
  for i in range(81):
   a=math.tau*i/80;pts.append((x+w/2+(w/2)*math.copysign(abs(math.cos(a))**.25,math.cos(a)),y+d/2+d/2*math.copysign(abs(math.sin(a))**.25,math.sin(a)),zz+.002*math.sin(i*2)))
  curve('basket_woven_row',pts,.004,wicker)
 for k in range(24):
  a=math.tau*k/24;xx=x+w/2+w/2*math.copysign(abs(math.cos(a))**.25,math.cos(a));yy=y+d/2+d/2*math.copysign(abs(math.sin(a))**.25,math.sin(a));curve('basket_upright',[(xx,yy,z),(xx,yy,z+.13)],.003,wicker)
 cushion('folded_towel',(x+.025,y+.02,z+.12),(x+w-.025,y+d-.02,z+.16),fabric)
rooms=[dict(id='master',floor='P0',x=2.98,X=3.82,y=-1.138,Y=-.618,z=0,front=-1,mirror='V15_mirror_back.001',shower=(1.7,-2.148,2.4,-.658),rug=(2.95,-1.92,3.70,-1.39)),dict(id='child',floor='P0',x=8.33,X=9.19,y=1.412,Y=1.932,z=0,front=1,mirror='V15_mirror_back',shower=(10.05,1.382,10.90,3.062),rug=(8.45,2.10,9.20,2.80)),dict(id='social',floor='P1',x=3.17,X=3.91,y=-2.013,Y=-1.493,z=2.8,front=1,mirror='V15_mirror_back.002',shower=(1.72,-2.003,2.52,-.653),rug=(3.18,-1.36,3.85,-.88))]
for r in rooms:
 bpy.context.window.scene=bpy.data.scenes['CP_V08_'+r['floor']];bpy.context.view_layer.update();col=bpy.data.collections.new('V27_WC_'+r['id']);bpy.data.collections['V08_'+r['floor']].children.link(col)
 x,X,y,Y,z,sgn=[r[k] for k in ('x','X','y','Y','z','front')];front=Y if sgn==1 else y;back=y if sgn==1 else Y
 # Keep approved lacquer; add lower storage and real woven baskets inside retained width.
 box('lower_shelf',(x+.02,y+.02,z+.17),(X-.02,Y-.02,z+.195),lacquer,.003)
 basket(x+.05,y+.10,z+.198,w=min(.29,(X-x)*.40));basket((x+X)/2+.025,y+.10,z+.198,w=min(.29,(X-x)*.40))
 # Existing mirrors replaced by a single flat reflective pane and fine metal border.
 mo=bpy.data.objects[r['mirror']];lo,hi=bounds(mo)
 for o in list(bpy.context.scene.objects):
  if o.name.startswith('V15_mirror'):
   a,b=bounds(o)
   if abs((a[0]+b[0])/2-(lo[0]+hi[0])/2)<.1 and abs(a[2]-lo[2])<.05:retire(o)
 my=(lo[1]+hi[1])/2+sgn*.035
 box('mirror_frame',(lo[0]-.008,my-.008,lo[2]-.008),(hi[0]+.008,my+.008,hi[2]+.008),chrome,.012)
 pane=box('mirror',(lo[0],my+sgn*.011-.001,lo[2]),(hi[0],my+sgn*.011+.001,hi[2]),mirror,0)
 for p in pane.data.polygons:p.use_smooth=False
 lamp('mirror_light',((x+X)/2,my+sgn*.035,lo[2]+.04),((x+X)/2,front+sgn*.5,z+.8),12,X-x)
 vase(x+.09,(y+Y)/2,z+.824);bottle(X-.09,back+sgn*.12,z+.824)
 lathe('toothbrush_cup',(X-.18,back+sgn*.12,z+.824),[(.001,0),(.027,0),(.029,.08),(.024,.08),(.022,.006),(.001,.006)],clay)
 for j in range(2):curve('toothbrush',[(X-.185+j*.014,back+sgn*.12,z+.84),(X-.19+j*.024,back+sgn*.12,z+.97)],.003,wood)
 # Freestanding towel rail beside cabinet; cloth folds are actual surface geometry.
 tx=X-.04;ty=front+sgn*.09
 curve('towel_rail',[(tx-.22,ty,z+.69),(tx,ty,z+.69)],.007,chrome)
 vs=[];N=32
 for j in range(N):
  for i in range(N):vs.append((tx-.21+.19*i/(N-1),ty+.012*math.sin(i*.65)+.006*math.sin(j*.4),z+.69-.29*j/(N-1)))
 towel=mesh('hanging_towel',vs,[(j*N+i,j*N+i+1,(j+1)*N+i+1,(j+1)*N+i) for j in range(N-1) for i in range(N-1)],fabric);towel.modifiers.new('Cotton thickness','SOLIDIFY').thickness=.003
 a,b,A,B=r['rug'];box('bath_mat',(a,b,z+.017),(A,B,z+.027),fabric,.01)
 for k in range(100):
  yy=b+(B-b)*random.random();xx=a+(A-a)*random.random();curve('rug_loop',[(xx,yy,z+.027),(xx+.009,yy,z+.034),(xx+.018,yy,z+.027)],.002,fabric)
 # Transparent shower screen extends to 1.95m; no bathtub is introduced.
 sx,sy,sX,sY=r['shower'];edge=sx if r['id']=='child' else sX
 screen=box('walkin_glass',(edge-.004,sy+.08,z+.09),(edge+.004,sy+.08+(sY-sy)*.56,z+1.98),glass,0)
 for p in screen.data.polygons:p.use_smooth=False
 curve('screen_channel',[(edge,sy+.08,z+.08),(edge,sy+.08+(sY-sy)*.56,z+.08)],.007,chrome)
 # Drain, control, handheld hose and shower shelf inside existing tray.
 box('linear_drain',(sx+.07,sy+.12,z+.083),(sX-.07,sy+.16,z+.086),chrome,.002)
 for j in range(12):box('drain_slot',(sx+.08+j*(sX-sx-.17)/12,sy+.124,z+.086),(sx+.083+j*(sX-sx-.17)/12,sy+.156,z+.087),clay,0)
 wallx=sX-.035 if r['id']=='child' else sx+.035;cy=(sy+sY)/2
 box('shower_control',(wallx-.012,cy-.055,z+1.0),(wallx+.012,cy+.055,z+1.12),chrome,.008)
 curve('shower_hose',[(wallx+.03,cy,z+1.03),(wallx+.05,cy+.12,z+.61),(wallx+.07,cy+.25,z+.72),(wallx+.06,cy+.19,z+1.20)],.006,chrome)
 curve('handheld',[(wallx+.06,cy+.19,z+1.17),(wallx+.06,cy+.19,z+1.36)],.014,chrome)
 box('shower_shelf',(sx+.07,sy+.20,z+1.28),(sX-.07,sy+.32,z+1.30),stone,.005);bottle(sx+.15,sy+.26,z+1.30)
 lamp('ceiling_soft',((x+X)/2,(sy+sY)/2,z+2.40),((x+X)/2,(sy+sY)/2,z),35,.65)
for name in added:
 o=bpy.data.objects[name]
 if o.type=='MESH' and o.active_material in (fabric,wood):uv(o,.25 if o.active_material==fabric else 1.4);o.data.uv_layers[-1].active_render=True
 o['reference']='wc1.png / wc2.png';o['validation']='visual proposal fitted to existing WC geometry; builder finish categories retained'
views=[v for v in json.loads((R/'model/visual-v08/views.json').read_text()) if v['id'].startswith('wc-')]
(O/'views.json').write_text(json.dumps(views,indent=2));(O/'verification.json').write_text(json.dumps(dict(objects=len(added),archived=replaced,poliigon=pol,rooms=rooms,limitations=['Builder lacquer/chrome retained rather than photographic oak/bronze','Existing fixture positions retained; no architectural approval','No bathtub introduced; shower accesses require visual QA']),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('Saved',target,'objects',len(added))
