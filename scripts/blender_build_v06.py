"""Independent v06 visual production. Keep v05 architecture and source correspondence."""
import bpy,bmesh,json,math,random
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/visual-v06';TARGET=ROOT/'model/blender/Casa_Palma_Master_v06.blend'
if TARGET.exists():raise RuntimeError('Do not overwrite existing v06')
random.seed(6006);main=bpy.data.scenes.new('CP_MASTER_V06');objects={};cols={}
def copycol(src,parent):
 c=bpy.data.collections.new(src.name.replace('V05','V06'));parent.children.link(c);cols[src.name]=c
 for o in src.objects:
  n=o.copy();n.name=o.name.replace('V05','V06');n['v05_source']=o.name
  if o.data:n.data=o.data.copy()
  c.objects.link(n);objects[o]=n
 for ch in src.children:copycol(ch,c)
for name in ['V05_P0','V05_P1','V05_ROOF_PARAMETRIC']:copycol(bpy.data.collections[name],main.collection)
cutters=bpy.data.collections.new('V06_CUTTERS');main.collection.children.link(cutters)
for old,o in list(objects.items()):
 for mod in o.modifiers:
  if mod.type=='BOOLEAN' and mod.object:
   t=mod.object
   if t not in objects:
    n=t.copy();n.data=t.data.copy();n.name=t.name.replace('V05','V06');cutters.objects.link(n);objects[t]=n
   mod.object=objects[t]
# Independent material data: no v05 shader modifications.
mm={}
for o in objects.values():
 if o.type not in ['MESH','CURVE']:continue
 for i,m in enumerate(o.data.materials):
  if not m:continue
  if m not in mm:n=m.copy();n.name='V06_'+m.name;mm[m]=n
  o.data.materials[i]=mm[m]
def oldmat(n):return mm[bpy.data.materials[n]]
linen=oldmat('V05_C_Linho_areia');stone=oldmat('V05_A_Pedra_sinterizada_tipo_Neolith');paint=oldmat('V05_A_Estuque_pintado');lacquer=oldmat('V05_A_MDF_hidrofugo_lacado');mineral=oldmat('V05_B_Porcelanico_limestone_areia');glass=oldmat('V05_A_Vidro_duplo');metal=oldmat('V05_A_Aluminio_antracite')
def material(name,color,rough=.5,metallic=0):
 m=bpy.data.materials.new('V06_'+name);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metallic;m['source']='authored v06';m['status']='decorative_proposal_unless_builder_category';return m
sage=material('C_sage_textile',(.24,.30,.20),.85);taupe=material('C_taupe_textile',(.30,.23,.17),.9);ceramic=material('A_sanitary_porcelain',(.86,.86,.82),.18);chrome=material('A_chrome_fittings',(.7,.72,.74),.15,1);wood=material('C_walnut_furniture',(.18,.085,.035),.36);leaf=material('C_olive_leaf',(.11,.19,.045),.5);soil=material('C_soil',(.035,.018,.009),.95);mirror=material('A_mirror',(.95,.95,.95),.025,1)
for m in [linen,sage,taupe,wood,mineral]:
 nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=180 if m!=wood else 6;tex.inputs['Detail'].default_value=2;b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.0007;nt.links.new(tex.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
col=cols['V05_P0'];added=[];replaced=[]
def mesh(name,v,f,mat,meta=None):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new('V06_D_'+name,me);col.objects.link(o);me.materials.append(mat);o['status']='visual_proposal_dimensions_from_retained_envelope';o['source']='authored bpy v06'
 for k,val in (meta or {}).items():o[k]=val
 added.append(o.name);return o
def box(name,lo,hi,mat,r=.008):
 x,y,z=lo;X,Y,Z=hi;o=mesh(name,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 if r:b=o.modifiers.new('Soft manufactured edge','BEVEL');b.width=r;b.segments=5
 return o
def curve(name,pts,r,mat):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=3;sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,v in zip(sp.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new('V06_D_'+name,d);col.objects.link(o);d.materials.append(mat);o['status']='decorative_proposal';added.append(o.name);return o
def remove_assembly(a):
 for o in list(col.all_objects):
  if o.get('assembly')==a:
   replaced.append(o.name)
   for c in list(o.users_collection):c.objects.unlink(o)
def cloth(name,x0,y0,x1,y1,z,mat,drop=.12):
 nx,ny=55,65;v=[]
 for j in range(ny):
  t=j/(ny-1);y=y0+(y1-y0)*t
  for i in range(nx):
   u=i/(nx-1);x=x0+(x1-x0)*u;edge=max(abs(u-.5)*2,abs(t-.5)*2);zz=z+.009*math.sin(u*48+t*11)+.006*math.sin(t*72-u*9)-drop*max(0,(edge-.87)/.13)**2;v.append((x,y,zz))
 o=mesh(name,v,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],mat);mod=o.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.004
 for p in o.data.polygons:p.use_smooth=True
 return o
def light(scene,name,pos,target,power=70,size=1.3,color=(1,.85,.68)):
 d=bpy.data.lights.new('V06_'+name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=bpy.data.objects.new(d.name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o['status']='lighting_study_not_installation_schedule';return o
def pillow(name,lo,hi,mat):
 o=box(name,lo,hi,mat,.085);x,y,z=lo;X,Y,Z=hi
 curve(name+'_piping',[(x+.04,y+.03,Z-.03),(X-.04,y+.03,Z-.03),(X-.03,Y-.04,Z-.03),(x+.03,Y-.04,Z-.03),(x+.04,y+.03,Z-.03)],.002,mat);return o
# Master bed: same furniture envelope, real layered upholstery and draped fabric.
remove_assembly('P0_bed_72');box('master_bed_base',(1.68,.86,.12),(3.68,2.46,.30),wood,.05);box('master_mattress',(1.72,.88,.30),(3.67,2.44,.53),linen,.075);box('master_headboard',(1.65,.82,.25),(1.77,2.49,1.18),taupe,.05);cloth('master_duvet',1.81,.86,3.71,2.46,.60,linen,.15);cloth('master_throw',3.12,.85,3.65,2.47,.625,sage,.12)
for y in [1.02,1.78]:pillow('master_pillow',(1.81,y,.60),(2.30,y+.57,.77),linen)
# Children: single bed retains source placement; crib retained with rounded details.
remove_assembly('P0_bed_127');box('child_base',(6.12,.41,.12),(7.02,2.41,.30),wood,.04);box('child_mattress',(6.13,.42,.30),(7.01,2.38,.49),linen,.06);box('child_headboard',(6.1,2.35,.2),(7.04,2.45,1.18),sage,.065);cloth('child_duvet',6.10,.40,7.04,2.28,.55,linen,.10);cloth('child_throw',6.09,.40,7.05,.98,.575,taupe,.10);pillow('child_pillow',(6.18,1.78,.56),(6.97,2.24,.73),sage)
# Finishes in measured sanitary-room envelopes; allocation remains a clearly tagged study.
for name,lo,hi in [('masterWC',(1.626,-2.187,.002),(3.914,-.619,.014)),('childWC',(8.261,1.333,.002),(10.969,3.271,.014))]:
 o=box(name+'_stone_floor',lo,hi,stone,.001);o['status']='room_finish_extent_CAD_interpretation_pending_validation'
# P0 ceiling only over occupied rooms, leaving stair strip open.
box('P0_ceiling',(1.355,-2.338,2.50),(9.75,3.572,2.53),oldmat('V05_A_Gesso_cartonado'),0)
# Curtains, physically folded mesh; rods at provisional ceiling height.
def curtain(name,x0,x1,y,z0,z1):
 v=[];n=90
 for z in [z0,z1]:
  for i in range(n):x=x0+(x1-x0)*i/(n-1);v.append((x,y+.035*math.sin(i/(n-1)*math.tau*7),z))
 o=mesh(name,v,[(i,i+1,n+i+1,n+i) for i in range(n-1)],linen);m=o.modifiers.new('Fabric thickness','SOLIDIFY');m.thickness=.0015
 for p in o.data.polygons:p.use_smooth=True
for label,x0,x1 in [('master',1.72,3.75),('children',6.38,7.80)]:
 curtain(label+'_curtainL',x0,x0+.26,3.19,.03,2.39);curtain(label+'_curtainR',x1-.26,x1,3.19,.03,2.39);curve(label+'_curtain_track',[(x0,3.19,2.41),(x1,3.19,2.41)],.012,metal)
# Wardrobe lacquer application, source dimensions retained.
for o in col.all_objects:
 if o.type=='MESH' and 'Wardrobe' in o.get('assembly',''):
  for i,m in enumerate(o.data.materials):
   if m and any(k in m.name.lower() for k in ['oak','wall','lacquer']):o.data.materials[i]=lacquer
# Bathrooms: CAD basin centres, open ceramic bowls and chrome taps rather than solid blocks.
def basin(name,cx,cy,z,wx,wy):
 v=[];rings=[(1,0),(1,.09),(.83,.095),(.65,-.015),(.32,-.05)]
 for scale,h in rings:
  for i in range(64):a=i*math.tau/64;v.append((cx+wx*.5*scale*math.cos(a),cy+wy*.5*scale*math.sin(a),z+h))
 f=[]
 for j in range(len(rings)-1):
  for i in range(64):f.append((j*64+i,j*64+(i+1)%64,(j+1)*64+(i+1)%64,(j+1)*64+i))
 f.append(tuple(range((len(rings)-1)*64,len(rings)*64)));o=mesh(name,v,f,ceramic)
 for p in o.data.polygons:p.use_smooth=True
 return o
for name,cx,cy in [('master',3.506,-.876),('child',8.652,1.590)]:
 basin(name+'_basin_CAD',cx,cy,.84,.415,.438)
# Preserve source bathroom cabinets, add realistic surfaces and mirror shaders by material name.
for o in list(col.all_objects):
 a=o.get('assembly','')
 if o.type=='MESH' and ('fitting' in a or 'shower' in a):
  for i,m in enumerate(o.data.materials):
   if not m:continue
   if any(k in m.name.lower() for k in ['chrome']):o.data.materials[i]=chrome
   elif 'mirror' in m.name.lower():o.data.materials[i]=mirror
   elif any(k in m.name.lower() for k in ['ceramic','white']):o.data.materials[i]=ceramic
  if len(o.data.vertices)==8:
   b=o.modifiers.new('Sanitary edge radius','BEVEL');b.width=.015;b.segments=4
# Living sofa rebuilt as upholstered modules within old footprint.
col=cols['V05_P1'];remove_assembly('P1_sofa');box('sofa_plinth',(6.70,-.28,2.94),(8.62,2.41,3.10),wood,.05);box('sofa_back',(6.69,-.29,3.08),(6.90,2.43,3.76),linen,.10)
for j in range(3):
 y=-.27+j*.88;pillow('sofa_seat_'+str(j),(6.88,y,3.10),(7.82,y+.84,3.32),linen);pillow('sofa_backcushion_'+str(j),(6.87,y+.02,3.32),(7.09,y+.80,3.72),linen)
pillow('chaise',(7.80,-.27,3.10),(8.64,.57,3.32),linen);pillow('sofa_sage',(7.00,.16,3.34),(7.25,.62,3.68),sage);pillow('sofa_taupe',(7.02,1.54,3.34),(7.25,2.04,3.68),taupe);cloth('sofa_throw',7.15,-.20,8.40,.40,3.345,taupe,.09)
# Curved timber chairs: use each source envelope and point toward table/desk.
assemblies=sorted({o.get('assembly') for o in col.all_objects if 'chair_' in o.get('assembly','')})
for a in assemblies:
 group=[o for o in col.all_objects if o.get('assembly')==a];vs=[o.matrix_world@Vector(v) for o in group for v in o.bound_box];x=sum([min(v.x for v in vs),max(v.x for v in vs)])/2;y=sum([min(v.y for v in vs),max(v.y for v in vs)])/2;z=min(v.z for v in vs);remove_assembly(a)
 angle=math.atan2((1.36 if y>-2 else -3.6)-y,(5.34 if y>-2 else 3.17)-x);forward=Vector((math.cos(angle),math.sin(angle),0));side=Vector((-forward.y,forward.x,0));centre=Vector((x,y,z))
 def pt(u,v,h):return tuple(centre+side*u+forward*v+Vector((0,0,h)))
 v=[pt(u,w,h) for h in [.43,.49] for u,w in [(-.21,-.2),(.21,-.2),(.21,.2),(-.21,.2)]];o=mesh(a+'_seat',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],linen);b=o.modifiers.new('Seat upholstery','BEVEL');b.width=.035;b.segments=4
 for u in [-.16,.16]:
  for v in [-.14,.14]:curve(a+'_leg',[pt(u*1.12,v*1.12,.015),pt(u,v,.45)],.019,wood)
 for h in [.64,.81]:curve(a+'_curvedback',[pt(.22*math.cos(t),-.19+.08*math.sin(t),h) for t in [math.pi*i/32 for i in range(33)]],.024,wood)
 for u in [-.18,.18]:curve(a+'_backpost',[pt(u,-.17,.44),pt(u,-.17,.81)],.016,wood)
# Social WC stone overlay and basin from CAD centre.
box('socialWC_stone_floor',(1.71,-2.037,2.802),(4.149,-.649,2.814),stone,.001);basin('social_basin_CAD',3.5587,-1.7801,3.64,.415,.438)
# Terrace detail: limestone joints, panel surround, added greenery fits available strips.
for i in range(5):curve('pool_front_joint_'+str(i),[(2.05+i*.60,-5.574,3.28),(2.05+i*.60,-5.574,4.025)],.0009,taupe)
for x in [2.045,5.055]:curve('pool_panel_jamb',[(x,-5.625,4.035),(x,-5.625,4.325)],.012,metal)
curve('pool_panel_base',[(2.045,-5.625,4.035),(5.055,-5.625,4.035)],.012,metal)
def plant(name,x,y,z,r=.14,h=.85):
 box(name+'_planter',(x-r,y-r,z),(x+r,y+r,z+.26),mineral,.05)
 for k in range(11):
  a=k*2.399;end=Vector((x+r*1.4*math.cos(a),y+r*1.4*math.sin(a),z+.3+h*(.55+random.random()*.45)));start=Vector((x,y,z+.24));curve(name+'_stem',[start,start.lerp(end,.5),end],.003,wood)
  for j in range(9):
   t=.25+j*.08;origin=start.lerp(end,t);ang=a+j*2.4;axis=Vector((math.cos(ang),math.sin(ang),.3));cross=Vector((-math.sin(ang),math.cos(ang),0));v=[]
   for q in range(7):u=q/6;mid=origin+axis*.14*u+Vector((0,0,.025*math.sin(u*math.pi)));v.extend([tuple(mid-cross*.025*math.sin(u*math.pi)),tuple(mid+cross*.025*math.sin(u*math.pi))])
   o=mesh(name+'_leaf',v,[(q*2,q*2+1,q*2+3,q*2+2) for q in range(6)],leaf)
   for p in o.data.polygons:p.use_smooth=True
for i,(x,y) in enumerate([(1.79,-4.05),(1.79,-4.55),(4.65,-5.18),(7.60,-4.50)]):plant('terrace_plant_'+str(i),x,y,3.16,.13,.7)
# A few shaped ceramics and books on tables, all authored and unbranded.
for x,y,z in [(5.32,1.35,3.60),(8.25,.65,3.19),(10.35,-1.82,3.60)]:
 for i in range(3):box('book',(x-.13,y-.09,z+i*.026),(x+.13,y+.09,z+(i+1)*.026),sage if i%2 else linen,.003)
# Scenes, cameras and explicitly provisional light plan.
scenes={}
for f in ['P0','P1']:
 s=bpy.data.scenes.new('CP_V06_'+f);s.collection.children.link(cols['V05_'+f]);s.world=bpy.data.scenes['CP_V05_CYCLES_PILOT'].world.copy()
 if f=='P1':s.collection.children.link(cols['V05_ROOF_PARAMETRIC'])
 s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.transmission_bounces=8;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.exposure=.25;scenes[f]=s
for name,pos,target,power,size in [('master',(3.5,1.8,2.43),(2.5,1.6,.4),75,2),('children',(7,1.2,2.43),(6.7,1.2,.4),55,1.5),('masterwc',(2.8,-1.5,2.4),(2.8,-1,.5),35,1),('childwc',(9.4,2.5,2.4),(9.4,2,.5),35,1),('hall',(8.9,-1.6,2.4),(8.9,-1,.4),30,1),('corridor',(5,-1.65,2.4),(5,-1.6,.3),25,1)]:light(scenes['P0'],name,pos,target,power,size)
for name,pos,target,power,size in [('living',(7,1,5.35),(7,1,3.3),100,3),('kitchen',(3,2,5.35),(2,1.5,3.5),70,2),('office',(10.5,-.8,4.9),(10,-1,3.4),35,1),('socialwc',(2.8,-1.3,4.9),(3,-1.5,3.3),30,.8)]:light(scenes['P1'],name,pos,target,power,size)
views=[]
def cam(id,room,f,pos,target,lens=23):
 s=scenes[f];d=bpy.data.cameras.new('V06_CAM_'+id);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.03;d.clip_end=200;s.camera=o;views.append(dict(id=id,room=room,floor=f,scene=s.name,camera=o.name,position=pos,target=target,lens=lens,status='preview_pending_review',limitations=['Vertical levels and selected fixture details remain provisional']))
cam('hall-a','Hall e escadas','P0',(8.95,-2.0,1.55),(10.1,.9,1.4),19);cam('hall-b','Hall e escadas','P0',(4.5,-1.65,1.55),(8.9,-1.6,1.3),22)
cam('suite-a','Suite principal','P0',(4.75,2.75,1.5),(2.45,1.45,.85),23);cam('suite-b','Suite principal','P0',(4.65,.30,1.55),(2.4,2,1),22)
cam('children-a','Quarto das criancas','P0',(5.35,.15,1.45),(6.85,1.65,.85),19);cam('children-b','Quarto das criancas','P0',(7.70,2.95,1.45),(6.2,.7,.8),20)
cam('wc-master-a','WC principal','P0',(3.77,-1.95,1.4),(2.4,-.9,1),16);cam('wc-master-b','WC principal','P0',(2.48,-2.0,1.45),(3.50,-.8,1.1),16)
cam('wc-child-a','WC das criancas','P0',(8.40,2.95,1.45),(9.9,1.7,1),18);cam('wc-child-b','WC das criancas','P0',(10.80,2.95,1.45),(8.8,1.65,1),18)
cam('living-a','Sala','P1',(9.45,3.45,4.35),(7.3,.3,3.5),25);cam('living-b','Sala','P1',(5.95,-.85,4.35),(8.3,1.5,3.6),24)
cam('wide-a','Sala e cozinha','P1',(9.5,3.1,4.35),(5.5,.9,3.65),24);cam('wide-b','Sala e cozinha','P1',(2.9,3.3,4.3),(7.1,.1,3.6),23)
cam('kitchen-a','Cozinha','P1',(5.5,-.8,4.35),(2.5,1.8,3.65),26);cam('kitchen-b','Cozinha','P1',(4.3,3.4,4.25),(2.2,1.4,3.6),24)
cam('dining-a','Jantar','P1',(6.8,3.4,4.25),(5.3,1.3,3.5),28);cam('dining-b','Jantar','P1',(4.4,-.65,4.25),(5.4,1.5,3.5),26)
cam('office-a','Escritorio','P1',(8.45,-.6,4.3),(10.35,-1.55,3.55),24);cam('office-b','Escritorio','P1',(10.80,-.50,4.25),(9.5,-1.5,3.5),22)
cam('wc-social-a','WC social','P1',(3.9,-.80,4.2),(2.3,-1.65,3.8),18);cam('wc-social-b','WC social','P1',(2.7,-.82,4.2),(3.55,-1.75,3.8),18)
cam('terrace-a','Terraco e piscina','P1',(7.2,-9.1,5.5),(3.7,-5.5,3.9),26);cam('terrace-b','Terraco e piscina','P1',(6.9,-3.0,4.9),(3.6,-6.6,3.8),24)
# Separate dusk world, shared geometry with no change to daytime interiors.
sunset=scenes['P1'].copy();sunset.name='CP_V06_TERRACE_DUSK';sunset.world=scenes['P1'].world.copy()
for n in sunset.world.node_tree.nodes:
 if n.type=='TEX_SKY':n.sun_elevation=math.radians(9);n.sun_rotation=math.radians(130)
 if n.type=='BACKGROUND':n.inputs['Strength'].default_value=.22
for i,(x,y) in enumerate([(1.8,-4.1),(4.65,-5.2),(7.5,-4.5)]):light(sunset,'terrace_warm_'+str(i),(x,y,3.6),(x,y,4.5),18,.25,(1,.58,.27))
for v in views:
 if v['id'].startswith('terrace'):v['scene']=sunset.name
main.world=scenes['P1'].world
(OUT/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n');(OUT/'build-report.json').write_text(json.dumps({'added_objects':added,'replaced_objects':replaced,'source':'Master v05','architecture_modified':False,'status':'visual_production_not_architectural_approval'},indent=2)+'\n',newline='\n')
bpy.context.window.scene=scenes['P1'];bpy.ops.wm.save_as_mainfile(filepath=str(TARGET));print('v06 saved;',len(views),'views;',len(added),'authored details')
