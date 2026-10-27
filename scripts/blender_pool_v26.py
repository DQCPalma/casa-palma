"""v26 reference chaise: three rounded plinths, deep seat, inclined back and sage cushion."""
import bpy,bmesh,ast,math,json,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v26';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v25.blend'
target=R/'model/blender/Casa_Palma_Master_v26.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];bpy.context.window.scene=s;bpy.context.view_layer.update()
water=bpy.data.objects['V09_POOL_water']
def sig(o):return hashlib.sha256(repr(([list(v.co) for v in o.data.vertices],list(map(list,o.matrix_world)))).encode()).hexdigest()
water_before=sig(water);archive=bpy.data.collections.new('V26_REPLACED_MATTRESS');archive.use_fake_user=True
for o in list(s.objects):
 if o.name.startswith(('V25_low_mattress','V25_head_bolster','V25_fabric_handle')):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
col=bpy.data.collections.new('V26_REFERENCE_CHAISE');bpy.data.collections['V10_POOL_CLIENT_LAYOUT'].children.link(col);added=[]
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V26_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)');tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','cushion','bounds')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='uv'],type_ignores=[]),'<helpers>','exec'))
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=bpy.ops.poliigon.poliigon_material(asset_id=7442,size='4K',do_apply=False,reuse_material=True)
cream=bpy.data.materials['V21_outdoor_cream_chenille'].copy();cream.name='V26_sand_chenille'
sage=bpy.data.materials['V21_outdoor_cream_chenille'].copy();sage.name='V26_sage_chenille';p=next(n for n in sage.node_tree.nodes if n.type=='BSDF_PRINCIPLED');links=sage.node_tree.links;old=p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
if old:
 mix=sage.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.42,.49,.29,1);links.new(old,mix.inputs[1]);links.new(mix.outputs[0],p.inputs['Base Color'])
metal=mat('olive_bronze',(.16,.17,.085),.30,.65)
def outline(x,y,w,l,r,z):
 pts=[]
 for cx,cy,deg in [(x+w/2-r,y+l/2-r,0),(x-w/2+r,y+l/2-r,90),(x-w/2+r,y-l/2+r,180),(x+w/2-r,y-l/2+r,270)]:
  for j in range(13):
   a=math.radians(deg+j*90/12);pts.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
 return pts
# Each ring includes curved corners in actual geometry, not shader-only rounding.
def rounded(name,x,y,w,l,z,h,m,r=.10,padded=False):
 profiles=[(.025,0),(0,.018),(0,h-.018),(.025,h)] if not padded else [(.065,0),(.018,.018),(0,.05),(-.006,h*.52),(.005,h-.04),(.04,h-.008),(.075,h)]
 vs=[]
 for inset,dz in profiles:vs+=outline(x,y,w-2*inset,l-2*inset,max(.02,r-inset),z+dz)
 N=52;fs=[tuple(range(N-1,-1,-1))]
 for k in range(len(profiles)-1):
  for i in range(N):fs.append((k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i))
 fs.append(tuple((len(profiles)-1)*N+i for i in range(N)));o=mesh(name,vs,fs,m);o.data.polygons[0].use_smooth=False;o.data.polygons[-1].use_smooth=False
 return o
cx=2.34319;cy=-6.80381
for k in range(3):rounded('triple_plinth_'+str(k+1),cx,cy,.84,1.78,4.032+k*.047,.043,metal,.13)
rounded('seat',cx,-6.53,.80,1.23,4.178,.255,cream,.13,True)
for z in (4.205,4.402):
 pts=outline(cx,-6.53,.765,1.195,.108,z);curve('seat_piping',pts+[pts[0]],.0022,cream)
# Curved upholstered back above a matching bronze shell, 60deg from horizontal.
start=len(added)
rounded('back_shell',cx,-7.36,.81,.70,4.25,.055,metal,.09)
rounded('back_cushion',cx,-7.35,.77,.66,4.303,.16,cream,.10,True)
pts=outline(cx,-7.35,.735,.625,.08,4.43);curve('back_piping',pts+[pts[0]],.0022,cream)
P=Vector((cx,-7.01,4.25));M=Matrix.Translation(P)@Matrix.Rotation(math.radians(-60),4,'X')@Matrix.Translation(-P)
for name in added[start:]:o=bpy.data.objects[name];o.matrix_world=M@o.matrix_world
# Small sage lumbar cushion leans against the back; sewn edge, subtle fabric creasing.
start=len(added);cushion('sage_pillow',(cx-.205,-7.02,4.43),(cx+.205,-6.88,4.83),sage)
P=Vector((cx,-6.95,4.43));M=Matrix.Translation(P)@Matrix.Rotation(math.radians(15),4,'X')@Matrix.Translation(-P)
for name in added[start:]:o=bpy.data.objects[name];o.matrix_world=M@o.matrix_world
for name in added:
 o=bpy.data.objects[name]
 if o.type=='MESH' and o.active_material in (cream,sage):uv(o,.25);o.data.uv_layers[-1].active_render=True
 o['reference']='cadeirao sofa piscina.jpeg';o['status']='visual interpretation, adapted to 1m platform; not measured manufacturer product'
bpy.context.view_layer.update();assert sig(water)==water_before
bs=[bounds(o) for o in col.all_objects if o.type=='MESH'];lo=[min(b[0][i] for b in bs) for i in range(3)];hi=[max(b[1][i] for b in bs) for i in range(3)];assert lo[0]>=1.84319 and hi[0]<=2.84319;assert lo[1]>=-7.93381 and hi[1]<=-5.78381
views=[]
for ident,scene,pos,aim,lens,scale in [('chaise-detail',s,(4.25,-5.05,5.2),(2.34,-6.65,4.42),42,None),('chaise-side',s,(4.7,-6.8,4.85),(2.34,-6.75,4.4),40,None),('pool-overview',bpy.data.scenes['CP_V24_POOL_MEASURED'],(9,-.6,8.6),(3.54,-6.7,4.25),36,9)]:
 d=bpy.data.cameras.new('V26_CAM_'+ident);o=bpy.data.objects.new(d.name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens
 if scale:d.type='ORTHO';d.ortho_scale=scale
 views.append(dict(id=ident,room=ident,floor='Terrace',scene=scene.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2));ref=Path(r'E:/OneDrive/GD1/Casa Alvalade/Fotos piscina/cadeirao sofa piscina.jpeg')
(O/'verification.json').write_text(json.dumps(dict(water_unchanged=True,pool_envelope_m=[3.88,2.8],chaise_bounds=[lo,hi],chaise_size=[hi[i]-lo[i] for i in range(3)],platform_clearance_each_side_m=.08,poliigon=list(pol),reference_sha256=hashlib.sha256(ref.read_bytes()).hexdigest(),status='visual reference interpretation; dimensions adapted, not exact product replica'),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v26 saved; bounds',lo,hi)

