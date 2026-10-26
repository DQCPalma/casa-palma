"""Children's reference furniture; authored meshes with licensed Poliigon materials.
Dimensions are editable proposals within the existing CAD room, not photo measurements.
"""
import bpy,bmesh,ast,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v18';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v17.blend'
target=R/'model/blender/Casa_Palma_Master_v18.blend';assert not target.exists()
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
col=bpy.data.collections.new('V18_CHILDREN_REFERENCE');bpy.data.collections['V08_P0'].children.link(col)
archive=bpy.data.collections.new('V18_REPLACED_CHILDREN');archive.use_fake_user=True
added=[];random.seed(18)
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V18_'").replace('wrinkles=.012*','wrinkles=.004*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)')
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
for o in list(bpy.data.collections['V08_P0'].all_objects):
 if o.get('assembly') in ('montessori_bed','cot') or any(k in o.name for k in ('D_child_art','child_wood_block','child_picture_book')) or o.name in ('V08_woven_rug_pile.001','V08_N0147_P0_rug_167'):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];boucle=bpy.data.materials['Poliigon_BoucleFabricBubbly_7827_4K'];ivory=bpy.data.materials['V17_ivory_cotton'];taupe=bpy.data.materials['V17_Poliigon_chenille_taupe']
rust=taupe.copy();rust.name='V18_terracotta_chenille'
for n in rust.node_tree.nodes:
 if n.type=='MIX_RGB' and n.blend_type=='MULTIPLY':n.inputs[2].default_value=(.66,.24,.09,1)
ink=mat('dark_thread',(.035,.025,.015),.7);rattan=mat('natural_rattan',(.43,.28,.12),.8);paper=mat('warm_paper',(.72,.62,.43),.86);sage=mat('leaf_sage',(.105,.16,.045),.8)
def uv(o,period=1):
 if o.type!='MESH':return
 me=o.data;layer=me.uv_layers.new(name='MetricUV')
 for p in me.polygons:
  axis=max(range(3),key=lambda i:abs(p.normal[i]));axes=[i for i in range(3) if i!=axis]
  for li in p.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co;layer.data[li].uv=(v[axes[0]]/period,v[axes[1]]/period)
def ell(name,c,scale,m):
 vs=[];fs=[];nu=40;nv=24
 for j in range(nv+1):
  t=math.pi*j/nv
  for i in range(nu):
   a=math.tau*i/nu;vs.append((c[0]+scale[0]*math.sin(t)*math.cos(a),c[1]+scale[1]*math.sin(t)*math.sin(a),c[2]+scale[2]*math.cos(t)))
 for j in range(nv):
  for i in range(nu):a=j*nu+i;b=j*nu+(i+1)%nu;fs.append((a,b,b+nu,a+nu))
 return mesh(name,vs,fs,m)
def beam(name,a,b,width,m):
 a=Vector(a);b=Vector(b);d=b-a;o=box(name,(-width/2,-width/2,0),(width/2,width/2,d.length),m,.004);o.location=a;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def rabbit(name,c,h=.27):
 x,y,z=c;s=h/.27
 def e(k,off,sc,ma):return ell(name+k,(x+off[0]*s,y+off[1]*s,z+off[2]*s),tuple(v*s for v in sc),ma)
 e('_body',(0,0,.09),(.055,.04,.075),boucle);e('_head',(0,-.006,.17),(.047,.04,.043),boucle)
 for sx in (-1,1):
  e('_ear',(sx*.024,0,.235),(.014,.014,.054),boucle);e('_foot',(sx*.038,-.032,.025),(.025,.037,.022),boucle);e('_arm',(sx*.055,-.005,.09),(.02,.02,.05),boucle);e('_eye',(sx*.018,-.044,.177),(.003,.002,.003),ink)
 e('_nose',(0,-.049,.16),(.005,.003,.004),ink)
def book(name,x,y,z,w=.16,h=.23):
 box(name+'_pages',(x,y,z),(x+w,y+.021,z+h),ivory,.001)
 box(name+'_cover',(x-.003,y-.004,z-.003),(x+w+.003,y,z+h+.003),paper,.001)
 # Author-created little house illustration in relief, no third-party cover image.
 box(name+'_print',(x+w*.25,y-.006,z+h*.24),(x+w*.75,y-.005,z+h*.58),rust,.001)
 mesh(name+'_roof',[(x+w*.18,y-.007,z+h*.58),(x+w*.5,y-.007,z+h*.85),(x+w*.82,y-.007,z+h*.58)],[(0,1,2)],rattan)
def plant(name,c):
 x,y,z=c;lathe(name+'_pot',c,[(0,0),(.065,0),(.082,.11),(.08,.13),(.065,.13),(.06,.11)],paper)
 for k in range(4):
  pts=[(x+.025*math.sin(j*.7+k),y+.03*j/8,z+.12-.025*j) for j in range(13)];curve(name+'_vine',pts,.002,sage)
  for j,p in enumerate(pts[1:]):
   a=(-1)**j*.055;ell(name+'_leaf',(p[0]+a*.6,p[1],p[2]),(.038,.017,.012),sage)
# House bed left, preserving a ~90x190cm mattress footprint.
box('bed_plinth',(5.31,.33,.025),(6.31,2.38,.24),wood,.009)
cushion('bed_mattress',(5.36,.38,.24),(6.26,2.33,.40),ivory)
for x in (5.31,6.25):
 for y in (.33,2.32):beam('house_post',(x+.03,y+.03,.03),(x+.03,y+.03,1.12),.06,wood)
for y in (.36,2.35):
 beam('house_roof',(5.34,y,1.12),(5.81,y,1.64),.065,wood);beam('house_roof',(5.81,y,1.64),(6.28,y,1.12),.065,wood)
beam('house_ridge',(5.81,.36,1.64),(5.81,2.35,1.64),.06,wood)
for x in (5.34,6.28):beam('house_eave',(x,.36,1.12),(x,2.35,1.12),.045,wood)
# Duvet grid with a weighted drop at foot and edges.
vs=[];fs=[]
for i in range(61):
 x=5.30+1.02*i/60
 for j in range(91):
  y=.28+1.91*j/90;edge=min(x-5.30,6.32-x,y-.28);z=.44-.18*math.exp(-max(0,edge)/.035)+.008*math.sin(y*31+x*8)+.004*math.sin(x*55+y*7);vs.append((x,y,z))
for i in range(60):
 for j in range(90):a=i*91+j;fs.append((a,a+1,a+92,a+91))
o=mesh('bed_duvet',vs,fs,ivory);o.modifiers.new('Cotton thickness','SOLIDIFY').thickness=.003
for cx in (5.61,6.04):cushion('bed_pillow',(cx-.21,1.90,.42),(cx+.21,2.27,.65),ivory)
cushion('accent_pillow',(5.54,1.87,.45),(5.98,2.06,.76),rust)
vs=[];fs=[]
for i in range(31):
 x=5.79+.56*i/30
 for j in range(61):
  y=.22+1.13*j/60;edge=min(6.32-x,y-.28);z=.46-.17*math.exp(-max(0,edge)/.035)+.013*math.sin(i*.5+j*.18);vs.append((x,y,z))
for i in range(30):
 for j in range(60):a=i*61+j;fs.append((a,a+1,a+62,a+61))
mesh('terracotta_throw',vs,fs,rust)
rabbit('bed_rabbit',(5.53,1.72,.46),.23)
# Cot on right, closed sides, mattress only; decorative toys remain outside.
x=7.34;y=1.55
box('cot_base',(x,y,.18),(x+.72,y+1.38,.25),wood,.008);cushion('cot_mattress',(x+.04,y+.04,.25),(x+.68,y+1.34,.35),ivory)
for xx in (x,x+.68):
 for yy in (y,y+1.34):box('cot_post',(xx,yy,.02),(xx+.04,yy+.04,.94),wood,.008)
for xx in (x+.02,x+.70):
 beam('cot_rail',(xx,y+.02,.92),(xx,y+1.36,.92),.045,wood)
 for j in range(22):curve('cot_spindle',[(xx,y+.065+j*.059,.25),(xx,y+.065+j*.059,.90)],.009,wood)
for yy in (y+.02,y+1.36):
 beam('cot_end',(x+.02,yy,.92),(x+.70,yy,.92),.045,wood)
 for j in range(11):curve('cot_spindle_end',[(x+.06+j*.059,yy,.25),(x+.06+j*.059,yy,.90)],.009,wood)
# Shelves outside the bed roof and the window opening.
for z in (1.0,1.30,1.60):
 box('book_ledge',(5.65,2.89,z),(6.20,3.05,z+.035),wood,.004)
 box('book_ledge_lip',(5.65,2.88,z),(6.20,2.902,z+.075),wood,.003)
 book('shelf_book',5.69,2.95,z+.036)
rabbit('shelf_rabbit',(6.05,2.96,1.635),.20)
box('left_shelf',(5.20,2.43,1.90),(5.40,2.99,1.935),wood,.005)
plant('shelf_plant',(5.31,2.72,1.935))
box('right_shelf',(7.90,1.89,1.65),(8.10,2.61,1.685),wood,.005)
plant('right_plant',(8.0,2.48,1.685));rabbit('right_rabbit',(8.0,2.12,1.685),.25)
# Soft round puff and coiled knitted puff, compact proposals.
ell('boucle_puff',(6.87,.64,.19),(.29,.29,.18),boucle)
ell('knitted_puff_core',(5.62,.02,.18),(.27,.27,.17),taupe)
for j in range(20):
 z=.035+j*.015;r=.27*math.sqrt(max(0,1-((z-.18)/.18)**2));pts=[]
 for i in range(401):
  a=math.tau*i/400;rr=r+.003*math.sin(i*1.5);pts.append((5.62+rr*math.cos(a),.02+rr*math.sin(a),z+.003*math.sin(i*1.5)))
 curve('puff_knit_ring',pts,.006,rattan)
# Rug full pile geometry; leaves floor borders exposed.
box('rug_back',(6.35,.15,.01),(7.97,1.48,.022),ivory,.01)
cv=bpy.data.curves.new('V18_rug_woven','CURVE');cv.dimensions='3D';cv.bevel_depth=.0025;cv.bevel_resolution=1
for i in range(100):
 for j in range(81):
  x=6.36+i*.016;y=.16+j*.016;h=.006+random.random()*.002;s=cv.splines.new('POLY');s.points.add(4)
  for p,v in zip(s.points,[(x,y,.024),(x+.003,y+.003,.024+h),(x+.007,y+.005,.026+h),(x+.010,y+.009,.024+h),(x+.013,y+.011,.024)]):p.co=(*v,1)
o=bpy.data.objects.new('V18_rug_woven',cv);col.objects.link(o);cv.materials.append(ivory);added.append(o.name)
# Wooden block tray and rainbow stacking toy.
box('block_tray',(6.57,1.12,.026),(6.94,1.40,.065),wood,.004)
for j in range(7):
 xx=6.60+(j%3)*.095;yy=1.15+(j//3)*.08;box('toy_block',(xx,yy,.065),(xx+.065,yy+.065,.13+(j%2)*.035),wood,.005)
for k in range(4):
 r=.17-k*.031;vs=[];fs=[]
 for yy in (.96,1.025):
  for rr in (r,r-.025):
   for j in range(41):a=math.pi*j/40;vs.append((7.35+rr*math.cos(a),yy,.025+rr*math.sin(a)))
 for j in range(40):
  fs.extend([(j,j+1,42+j,41+j),(82+j,123+j,124+j,83+j),(j,82+j,83+j,j+1),(41+j,42+j,124+j,123+j)])
 fs.extend([(0,41,123,82),(40,122,163,81)]);mesh('rainbow_arch',vs,fs,wood)
# Sheep rocking toy with actual rocker profiles, soft body, ears and face.
for yy in (.38,.68):
 pts=[(7.64+.31*math.sin(-1.0+2*j/50),yy,.05+.18*(1-math.cos(-1.0+2*j/50))) for j in range(51)];curve('sheep_rocker',pts,.025,wood)
ell('sheep_body',(7.66,.53,.34),(.21,.12,.16),boucle);ell('sheep_head',(7.46,.53,.47),(.10,.08,.10),boucle);ell('sheep_muzzle',(7.38,.53,.44),(.07,.06,.05),ivory)
for xx in (7.51,7.80):
 for yy in (.44,.62):ell('sheep_leg',(xx,yy,.19),(.035,.035,.13),boucle)
for yy in (.45,.61):ell('sheep_ear',(7.48,yy,.51),(.05,.025,.035),ivory)
ell('sheep_eye',(7.41,.465,.49),(.009,.006,.009),ink);ell('sheep_tail',(7.88,.53,.39),(.04,.035,.04),boucle)
# Woven toy basket, hollow rim and criss-cross strands.
cx=7.78;cy=1.19
for j in range(27):
 z=.03+j*.008;r=.145+.025*j/26;curve('basket_weft',[(cx+r*math.cos(a*math.tau/100),cy+r*math.sin(a*math.tau/100),z) for a in range(101)],.0035,rattan)
for i in range(48):
 a=i*math.tau/48;curve('basket_warp',[(cx+(.145+.025*j/26+.003*math.sin(j*math.pi))*math.cos(a),cy+(.145+.025*j/26+.003*math.sin(j*math.pi))*math.sin(a),.03+j*.008) for j in range(27)],.003,rattan)
rabbit('basket_rabbit',(7.78,1.19,.12),.29)
# Timber framed botanical/nursery pictures, author-made relief motifs.
for side,y in [('left',.95),('right',.84)]:
 x=5.205 if side=='left' else 8.10;front=x+.027 if side=='left' else x-.027
 box('picture_frame_'+side,(min(x,front),y,1.46),(max(x,front),y+.43,2.03),wood,.004)
 plane=front+.002 if side=='left' else front-.002
 box('picture_paper_'+side,(plane-.001,y+.018,1.478),(plane+.001,y+.412,2.012),paper,.001)
 for k in range(3):
  yy=y+.08+k*.12;curve('picture_stem',[(plane+.002,yy,1.54),(plane+.002,yy+.02,1.82)],.0018,rattan)
  for j in range(3):ell('picture_leaf',(plane+.003,yy+.025*(-1)**j,1.60+j*.07),(.002,.027,.018),rattan)
# Paper globe pendant, translucent shell and ribs; no architecture edits.
paper.node_tree.nodes.get('Principled BSDF')
pendant=ell('paper_globe',(6.72,1.60,2.06),(.31,.31,.27),paper)
for k in range(18):
 a=k*math.tau/18;curve('paper_rib',[(6.72+.312*math.sin(t)*math.cos(a),1.60+.312*math.sin(t)*math.sin(a),2.06+.272*math.cos(t)) for t in [.1+j*(math.pi-.2)/70 for j in range(71)]],.0008,rattan)
curve('pendant_cable',[(6.72,1.60,2.33),(6.72,1.60,2.49)],.002,ink)
# Metric UVs, with fine cloth repetition and larger timber panels.
for name in added:
 o=bpy.data.objects[name];o['source_reference']='quarto das crianças.png';o['status']='visual proposal; not manufactured child furniture';uv(o,.25 if o.active_material in (rust,taupe) else .6 if o.active_material==boucle else 1.4)
views=[];s=bpy.data.scenes['CP_V08_P0']
for ident,loc,aim,lens in [('children-wide',(6.85,-.03,1.46),(6.75,1.72,.87),19),('children-bed',(7.96,.42,1.42),(5.85,1.47,.79),23),('children-play',(6.34,.20,1.28),(7.45,1.72,.65),24)]:
 d=bpy.data.cameras.new('V18_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room='Quarto das crianças',floor='P0',scene=s.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8')
(O/'provenance.json').write_text(json.dumps({'reference':'E:/OneDrive/GD1/Casa Alvalade/Fotos modelo/quarto das crianças.png','poliiigon':[7827,7760,7442],'textures':'licensed external local library, not redistributed','new_objects':len(added),'architecture':'preserved','furniture_dimensions':'proposed, not photo measurements','cot':'mattress only, toys outside','status':'visual study; not final approved'},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('Children v18 saved:',len(added),'objects')
