"""v30: photo-led bunk, fitted hall joinery, child wardrobe and sideboards."""
import bpy,bmesh,ast,math,json,random
from pathlib import Path
from mathutils import Vector,Matrix
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v30';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v29.blend'
assert not (R/'model/blender/Casa_Palma_Master_v30.blend').exists()
added=[];retired=[];random.seed(30)
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V30_'").replace('wrinkles=.012*','wrinkles=.003*'))
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
t=ast.parse((R/'scripts/blender_children_v18.py').read_text());exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='uv'],type_ignores=[]),'<uv>','exec'))
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=None
pol=str(bpy.ops.poliigon.poliigon_material(asset_id=7760,size='4K',do_apply=False,reuse_material=True))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];linen=bpy.data.materials['V17_ivory_cotton'];fabric=bpy.data.materials['V21_outdoor_cream_chenille'];white=bpy.data.materials['V08_V05_A_MDF_hidrofugo_lacado'];bronze=mat('brushed_brass',(.34,.23,.11),.3,.72)
curtain=fabric.copy();curtain.name='V30_muted_caramel_textile'
bs=next(n for n in curtain.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for l in list(bs.inputs['Base Color'].links):curtain.node_tree.links.remove(l)
bs.inputs['Base Color'].default_value=(.40,.245,.155,1)
archive=bpy.data.collections.new('V30_ARCHIVED');archive.use_fake_user=True

def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o);retired.append(o.name)
for o in list(bpy.data.collections['V29_CHILDREN_BUNK'].objects):retire(o)
col=bpy.data.collections.new('V30_BUNK');bpy.data.collections['V08_P0'].children.link(col)
def panel(name,lo,hi,m=wood,r=.003):
 o=box(name,lo,hi,m,r)
 for p in o.data.polygons:p.use_smooth=False
 return o
# Bed follows left wall; positive Y is window/right side in frontal view.
x=5.205;X=6.255;y=.07;Y=2.15;top=2.46
panel('back',(x,y,.04),(x+.022,Y,top))
panel('top',(x,y,top-.028),(X,Y,top))
for yy in (y,Y-.028):panel('end',(x,yy,.04),(X,yy+.028,top))
for floor in (.15,1.30):
 panel('deck',(x+.022,y+.028,floor),(X-.018,Y-.028,floor+.035))
 cushion('mattress',(x+.045,y+.05,floor+.035),(X-.045,Y-.05,floor+.18),linen)
 cushion('quilt',(x+.045,y+.09,floor+.17),(X-.015,Y-.12,floor+.23),linen)
 cushion('sleep_pillow',(x+.08,y+.12,floor+.22),(X-.10,y+.55,floor+.40),linen)
 cushion('accent_pillow',(x+.14,y+.14,floor+.36),(X-.18,y+.32,floor+.57),curtain)
 # A real draped runner crossing the bed, with a soft hem.
 vs=[];fs=[];N=60;M=22
 for j in range(M):
  yy=1.08+.48*j/(M-1)
  for i in range(N):
   xx=x+.07+1.035*i/(N-1);drop=max(0,xx-(X-.07))*.95
   zz=floor+.238-drop+.006*math.sin(i*.48+j*.7)+.003*math.sin(j*1.7)
   vs.append((xx,yy,zz))
 for j in range(M-1):
  for i in range(N-1):a=j*N+i;fs.append((a,a+1,a+N+1,a+N))
 ob=mesh('draped_runner',vs,fs,fabric);ob.modifiers.new('Woven hem thickness','SOLIDIFY').thickness=.002
 # Perforated boards, diamond openings modeled through the thickness.
 vs=[];fs=[];rows=5;cols=36;z0=floor-.09;z1=floor+.235
 for j in range(rows):
  for i in range(cols):
   a=y+.026+(Y-y-.052)*i/cols;b=y+.026+(Y-y-.052)*(i+1)/cols;c=z0+(z1-z0)*j/rows;d=z0+(z1-z0)*(j+1)/rows;cy=(a+b)/2;cz=(c+d)/2
   pts=[(a,c),(b,c),(b,d),(a,d),(cy,cz-.009),(cy+.006,cz),(cy,cz+.009),(cy-.006,cz)]
   k=len(vs);vs += [(X,yy,zz) for yy,zz in pts]
   fs += [tuple(k+t for t in q) for q in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]]
 ob=mesh('diamond_perforated_guard',vs,fs,wood)
 for p in ob.data.polygons:p.use_smooth=False
 ob.modifiers.new('Timber thickness','SOLIDIFY').thickness=.022
 bevel=ob.modifiers.new('Perforation edge','BEVEL');bevel.width=.0005;bevel.segments=2
 for zz in (z0,z1):panel('guard_edge',(X-.013,y+.02,zz-.013),(X+.018,Y-.02,zz+.013),wood,.002)
 # Tall gathered linen curtains rather than short flat strips.
 low=floor+.24;high=1.255 if floor<1 else 2.32
 for ya,width in ((y+.03,.28),(Y-.34,.30)):
  vs=[];fs=[];nx=64;nz=22
  for j in range(nz):
   t=j/(nz-1)
   for i in range(nx):
    u=i/(nx-1);yy=ya+width*u;xx=X-.065+.025*math.cos(u*math.tau*6)+.004*math.sin(t*8+u*9);zz=low+(high-low)*t+.006*(1-t)*math.sin(u*18)
    vs.append((xx,yy,zz))
  for j in range(nz-1):
   for i in range(nx-1):a=j*nx+i;fs.append((a,a+1,a+nx+1,a+nx))
  ob=mesh('gathered_linen_curtain',vs,fs,curtain);ob.modifiers.new('Fabric body','SOLIDIFY').thickness=.0015
 # Left reading globe and scalloped book ledge.
 zz=floor+.77
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.048,location=(x+.10,y+.23,zz));ob=bpy.context.object;ob.name='V30_reading_globe'
 for c in list(ob.users_collection):c.objects.unlink(ob)
 col.objects.link(ob);added.append(ob.name)
 glow=mat('opal_globe',(1,.85,.65),.4);b=next(n for n in glow.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Emission Color'].default_value=(1,.72,.40,1);b.inputs['Emission Strength'].default_value=2;ob.data.materials.append(glow)
 for p in ob.data.polygons:p.use_smooth=True
 ld=bpy.data.lights.new(ob.name,'POINT');ld.energy=4;ld.color=(1,.76,.51);ld.shadow_soft_size=.08;lo=bpy.data.objects.new(ld.name,ld);col.objects.link(lo);lo.location=(x+.19,y+.23,zz)
 panel('bookshelf',(x+.022,.72,floor+.66),(x+.17,1.29,floor+.685))
 for i in range(3):
  panel('book_pages',(x+.04,.76+i*.15,floor+.69),(x+.075,.88+i*.15,floor+.91-i*.015),linen,.001)
  panel('book_cover',(x+.076,.755+i*.15,floor+.685),(x+.080,.885+i*.15,floor+.915-i*.015),curtain,.001)
 for i in range(8):
  yy=.74+i*.071;curve('scalloped_ledge',[(x+.175,yy+t*.069/12,floor+.69+.018*math.sin(t*math.pi/12)) for t in range(13)],.005,wood)
# Continuous arched frame at top, visually like the reference.
vs=[];fs=[]
for i in range(97):
 yy=y+(Y-y)*i/96;z=1.77+.65*math.sqrt(max(0,1-((yy-(Y+y)/2)/((Y-y)/2))**2));vs.extend([(X+.005,yy,z),(X+.005,yy,top)])
for i in range(96):fs.append((2*i,2*i+1,2*i+3,2*i+2))
ob=mesh('arched_front',vs,fs,wood);ob.modifiers.new('Solid oak frame','SOLIDIFY').thickness=.027
for p in ob.data.polygons:p.use_smooth=False
# RIGHT/window-side stairs: five storage drawers; climb away from camera toward back wall.
for i in range(5):
 front=6.565-i*.265;back=front-.265;h=(i+1)*.267
 panel('drawer_step_carcass',(back,2.155,.035),(front,2.735,h))
 panel('drawer_step_tread',(back-.005,2.15,h-.022),(front+.012,2.74,h),wood,.004)
 panel('drawer_step_front',(front+.002,2.171,max(.045,h-.245)),(front+.022,2.719,h-.035),wood,.002)
 curve('drawer_knob_stem',[(front+.022,2.445,h-.14),(front+.037,2.445,h-.14)],.005,bronze)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.009,location=(front+.041,2.445,h-.14));ob=bpy.context.object;ob.name='V30_drawer_brass_knob'
 for c in list(ob.users_collection):c.objects.unlink(ob)
 col.objects.link(ob);ob.data.materials.append(bronze);added.append(ob.name)
# Remove intersecting remnants of old bedside objects; keep room décor elsewhere.
for ob in list(bpy.data.collections['V18_CHILDREN_REFERENCE'].objects):
 if ob.type not in ('MESH','CURVE'):continue
 a,b=bounds(ob)
 if a[0]<6.57 and b[0]>5.18 and a[1]<2.75 and b[1]>2.12 and a[2]<2.46:retire(ob)
# Child wardrobe in right-hand entrance recess, six doors and fitted interior.
col=bpy.data.collections.new('V30_CHILD_WARDROBE');bpy.data.collections['V08_P0'].children.link(col)
for yy in (-.90,1.14):panel('wardrobe_end',(8.02,yy,.04),(8.60,yy+.022,2.485))
panel('wardrobe_back',(8.578,-.90,.04),(8.60,1.162,2.485))
for zz in (.065,2.46):panel('wardrobe_shelf',(8.02,-.90,zz),(8.60,1.162,zz+.022))
for k in range(3):
 a=-.90+k*.687
 if k:panel('wardrobe_partition',(8.02,a,.08),(8.58,a+.018,2.46))
 for yy in (a+.004,a+.346):
  panel('wardrobe_door',(7.995,yy,.095),(8.02,yy+.333,2.46))
  curve('wardrobe_pull',[(7.979,yy+.29,1.02),(7.979,yy+.29,1.35)],.006,bronze)
 panel('wardrobe_top_shelf',(8.04,a+.023,2.02),(8.575,a+.665,2.045))
 curve('clothes_rail',[(8.30,a+.025,1.84),(8.30,a+.66,1.84)],.012,bronze)
 for zz in (.24,.46):panel('wardrobe_internal_drawer',(8.06,a+.028,zz),(8.55,a+.655,zz+.19),wood,.002)
# Fitted hall: exact stepped underside of existing stair mesh, no stair geometry change.
col=bpy.data.collections.new('V30_HALL_JOINERY');bpy.data.collections['V08_P0'].children.link(col)
steps=[]
for ob in list(bpy.context.scene.objects):
 if ob.type=='MESH' and ob.name.endswith('_P0_stair'):
  a,b=bounds(ob)
  if b[2]-a[2]<.13:steps.append((a[1],b[1],a[2]))
for ob in list(bpy.context.scene.objects):
 if 'under_stair_storage' in ob.name or '_P0_hall_return' in ob.name:retire(ob)
for i,(a,b,h) in enumerate(sorted(steps)):
 if h<.2:continue
 h=min(h-.012,2.485)
 panel('understair_body',(9.875,a+.003,.03),(10.83,b-.003,h),white,.0015)
 panel('understair_front',(9.844,a+.004,.045),(9.868,b-.004,h-.006),white,.0015)
 if h>.5:curve('understair_pull',[(9.827,(a+b)/2,.18),(9.827,(a+b)/2,min(.40,h-.10))],.005,bronze)
# Hall return to the 2.50 m ceiling.
panel('hall_return_body',(8.86,.662,.03),(9.82,1.262,2.485),white,.002)
for i in range(2):
 a=8.864+i*.478;panel('hall_return_door',(a,.634,.06),(a+.472,.658,2.475),white,.002)
 curve('hall_return_pull',[(a+.40,.618,1.04),(a+.40,.618,1.36)],.006,bronze)
# Sideboards enlarged 0.75 -> 1.05 m and pulled 15 cm into room; reversible niche updated.
bpy.context.window.scene=bpy.data.scenes['CP_V08_P1'];bpy.context.view_layer.update()
for ob in list(bpy.data.collections['V19_LIVING_KITCHEN'].objects):
 if 'sideboard_' not in ob.name:continue
 a,b=bounds(ob);cx=(a[0]+b[0])/2;c=5.015 if cx<6 else 7.015
 if not any(k in ob.name for k in ('vase','branch','leaf')):ob.matrix_world=Matrix.Translation((c,-.15,0))@Matrix.Diagonal((1.4,1,1,1))@Matrix.Translation((-c,0,0))@ob.matrix_world
 else:ob.location.y-=.15
for ob in bpy.data.collections['V20_OFFICE_AND_CORRECTIONS'].objects:
 if any(k in ob.name for k in ('recess_cutter','niche_back','niche_return','niche_top')):
  a,b=bounds(ob);cx=(a[0]+b[0])/2;c=5.015 if cx<6 else 7.015
  ob.matrix_world=Matrix.Translation((c,0,0))@Matrix.Diagonal((1.4,1,1,1))@Matrix.Translation((-c,0,0))@ob.matrix_world
# All newly modeled meshes get metric UVs and traceable proposal status.
for name in added:
 ob=bpy.data.objects[name]
 if ob.type=='MESH':
  uv(ob,1.4 if ob.active_material==wood else .35)
  if ob.data.uv_layers:ob.data.uv_layers[-1].active_render=True
 ob['design_status']='visual proposal, not fabrication approved';ob['revision']='v30'
views=[]
def camera(id,scene,pos,target,lens,label):
 s=bpy.data.scenes[scene];d=bpy.data.cameras.new('V30_CAM_'+id);ob=bpy.data.objects.new(d.name,d);s.collection.objects.link(ob);ob.location=pos;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=id,room=label,scene=scene,camera=ob.name,floor='P0' if scene.endswith('P0') else 'P1'))
camera('bunk','CP_V08_P0',(7.90,.55,1.48),(5.78,1.40,1.23),17,'Beliche e degraus-gaveta à direita')
camera('bunk-detail','CP_V08_P0',(7.48,1.44,1.22),(5.72,2.1,.93),23,'Escada com arrumação junto à janela')
camera('wardrobe','CP_V08_P0',(6.55,1.15,1.44),(8.31,.10,1.25),22,'Roupeiro à direita da entrada')
camera('hall','CP_V08_P0',(8.98,-1.94,1.45),(9.89,.30,1.18),22,'Armários ajustados à escada e ao teto')
camera('sideboards','CP_V08_P1',(6.05,1.65,4.15),(6.02,3.81,3.61),22,'Aparadores de 1,05 m menos encastrados')
(O/'views.json').write_text(json.dumps(views,indent=2),encoding='utf-8')
(O/'verification.json').write_text(json.dumps(dict(poliigon=pol,added=len(added),archived=retired,bunk_stair_side='right_positive_Y_near_window',stair_drawers=5,sideboard_width_m=1.05,sideboard_pull_forward_m=.15,wardrobe_envelope=[[7.995,-.9,.04],[8.60,1.162,2.485]],hall_ceiling_gap_m=.015,understair_gap_m=.012,status='visual_proposal_not_fabrication_approved'),indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v30.blend'),compress=True)
print('v30 saved',len(added),'objects')

