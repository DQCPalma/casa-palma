"""v25 client depth correction and low upholstered pool lounge."""
import bpy,bmesh,ast,math,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v25';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v24.blend'
target=R/'model/blender/Casa_Palma_Master_v25.blend';assert not target.exists()
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];bpy.context.window.scene=s;bpy.context.view_layer.update()
pool=bpy.data.collections['V10_POOL_CLIENT_LAYOUT'];water=bpy.data.objects['V09_POOL_water']
def sig(o):return hashlib.sha256(repr(([list(v.co) for v in o.data.vertices],list(map(list,o.matrix_world)))).encode()).hexdigest()
water_before=sig(water)
archive=bpy.data.collections.new('V25_OLD_HIGH_CHAISE');archive.use_fake_user=True
for o in list(pool.all_objects):
 if 'chaise_right' in o.name:
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
# Extend only geometry behind the pool water's rear edge. Copy data before editing.
changed=[]
for o in list(pool.all_objects):
 if o.type not in ('MESH','CURVE'):continue
 points=list(o.data.vertices) if o.type=='MESH' else [p for sp in o.data.splines for p in sp.points]
 if not any((o.matrix_world@Vector(p.co[:3])).y < -7.334 for p in points):continue
 o.data=o.data.copy();inv=o.matrix_world.inverted();points=list(o.data.vertices) if o.type=='MESH' else [p for sp in o.data.splines for p in sp.points]
 for p in points:
  w=o.matrix_world@Vector(p.co[:3])
  if w.y < -7.334:
   w.y-=.20;v=inv@w
   if o.type=='MESH':p.co=v
   else:p.co=(*v,p.co[3])
 changed.append(o.name)
col=bpy.data.collections.new('V25_LOW_POOL_LOUNGE');pool.children.link(col);added=[]
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V25_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)');tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','curve','lathe','cushion','bounds')],type_ignores=[]),'<helpers>','exec'))
tree=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('ell','uv')],type_ignores=[]),'<helpers>','exec'))
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=bpy.ops.poliigon.poliigon_material(asset_id=7442,size='4K',do_apply=False,reuse_material=True)
linen=bpy.data.materials['V21_outdoor_cream_chenille'];taupe=bpy.data.materials['V17_Poliigon_chenille_taupe'];black=bpy.data.materials['V19_black_metal'];glass=bpy.data.materials['V22_lantern_glass'];wax=bpy.data.materials['V22_candle_wax'];led=bpy.data.materials['V21_LED2700K']
# Entire support is upholstery, directly on the stone, no timber frame or legs.
cushion('low_mattress',(1.96319,-7.56381,4.032),(2.72319,-5.90381,4.172),linen)
cushion('head_bolster',(1.99319,-7.52381,4.165),(2.69319,-7.10381,4.395),taupe)
# Small sewn carry loops on the mattress sides.
for x in (1.965,2.72):curve('fabric_handle',[(x,-6.83,4.09),(x+(-.02 if x<2 else .02),-6.77,4.08),(x,-6.71,4.09)],.006,linen)
# Left end when facing pool: +X. Lantern sits on free front strip of enlarged rear platform.
x,y,z=5.07319,-7.44381,4.03;w=.18;h=.29
for zz in (z,z+h):box('lantern_frame',(x-w/2,y-w/2,zz),(x+w/2,y+w/2,zz+.012),black,.003)
for xx in (x-w/2,x+w/2-.007):
 for yy in (y-w/2,y+w/2-.007):box('lantern_post',(xx,yy,z),(xx+.007,yy+.007,z+h),black,.001)
for xx in (x-w/2+.007,x+w/2-.009):
 o=box('glass',(xx,y-w/2+.007,z+.012),(xx+.002,y+w/2-.007,z+h),glass,0)
 for p in o.data.polygons:p.use_smooth=False
for yy in (y-w/2+.007,y+w/2-.009):
 o=box('glass',(x-w/2+.007,yy,z+.012),(x+w/2-.007,yy+.002,z+h),glass,0)
 for p in o.data.polygons:p.use_smooth=False
lathe('candle',(x,y,z+.013),[(0,0),(.035,0),(.035,.17),(0,.17)],wax)
curve('wick',[(x,y,z+.183),(x,y,z+.193)],.001,black);ell('flame',(x,y,z+.201),(.004,.004,.013),led)
curve('lantern_handle',[(x+.05*math.cos(i*math.pi/24),y,z+h+.02+.06*math.sin(i*math.pi/24)) for i in range(25)],.0025,black)
d=bpy.data.lights.new('V25_candle_light','POINT');d.energy=.7;d.color=(1,.48,.16);d.shadow_soft_size=.02;o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(x,y,z+.21)
for name in added:
 o=bpy.data.objects[name]
 if o.type=='MESH' and o.active_material in (linen,taupe):uv(o,.25);o.data.uv_layers[-1].active_render=True
bpy.context.view_layer.update();assert sig(water)==water_before
lo,hi=bounds(bpy.data.objects['V09_POOL_rear_platform']);assert abs(hi[1]-lo[1]-.6)<.0001
views=[]
for ident,scene,pos,aim,scale,lens in [('pool-overview',bpy.data.scenes['CP_V24_POOL_MEASURED'],(9,-.6,8.6),(3.54,-6.7,4.25),9,36),('low-lounge',s,(4.2,-5.0,5.4),(2.35,-6.65,4.17),None,36),('rear-platform',s,(5.5,-5.6,5.3),(4.3,-7.6,4.12),None,32)]:
 d=bpy.data.cameras.new('V25_CAM_'+ident);o=bpy.data.objects.new(d.name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens
 if scale:d.type='ORTHO';d.ortho_scale=scale
 views.append(dict(id=ident,room=ident,floor='Terrace',scene=scene.name,camera=o.name))
(O/'views.json').write_text(json.dumps(views,indent=2));(O/'verification.json').write_text(json.dumps(dict(water_unchanged=sig(water)==water_before,pool_envelope_m=[3.88,2.8],rear_platform_depth_m=hi[1]-lo[1],rear_boundary_y=-8.13381,previous_slab_boundary_y=-7.93381,site_envelope_status='client dimensional correction; slab/CAD compatibility pending',mattress_m=[.76,1.66,.14],bolster_m=[.70,.42,.23],poliigon=list(pol),changed_objects=changed),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print('v25 saved. Rear platform 0.60m; water unchanged; mattress without legs.')
