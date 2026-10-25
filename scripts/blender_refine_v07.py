"""Second visual pass: support contacts, furniture construction, lighting and textiles."""
import bpy,bmesh,math,random,json,ast
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v07';added=[];replaced=[];random.seed(7071)
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text())
sage=bpy.data.materials['V07_C_sage_textile']
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]),'<v07 helpers>','exec'))
linen=bpy.data.materials['V07_V05_C_Linho_areia'];sage=bpy.data.materials['V07_C_sage_textile'];taupe=bpy.data.materials['V07_C_taupe_textile'];wood=bpy.data.materials['V07_C_walnut_furniture'];paper=bpy.data.materials['V07_paper'];chrome=bpy.data.materials['V07_A_chrome_fittings'];clay=bpy.data.materials['V07_clay'];porcelain=bpy.data.materials['V07_porcelain_tableware'];lacquer=bpy.data.materials['V07_V05_A_MDF_hidrofugo_lacado']
# Seat foam contact: boxed upholstery below soft crowned top.
col=bpy.data.collections['V07_P1']
for o in list(col.all_objects):
 if o.type=='MESH' and ('sewn_' in o.name and any(s in o.name for s in ['sofa_seat','chaise'])):
  lo,hi=bounds(o);box('seat_boxing',(lo[0]+.016,lo[1]+.016,lo[2]),(hi[0]-.016,hi[1]-.016,hi[2]-.035),linen,.04)
# Remove inherited decorative cubes only; retain original v06 file.
for o in list(col.all_objects):
 if o.type=='MESH':
  lo,hi=bounds(o)
  if 5.12<lo[0]<5.55 and 1.10<lo[1]<1.6 and 3.595<lo[2]<3.8 and 'V07_N' in o.name:unlink(o)
# Glass: use shading normals split at the flat base to avoid metal-like cylinder distortion.
for o in col.all_objects:
 if o.name.startswith('V07_tumbler') and o.type=='MESH':
  for p in o.data.polygons:
   if abs(p.normal.z)>.95:p.use_smooth=False
# Replace bedside lamp cylinders with turned ceramic base and pleated fabric shade.
col=bpy.data.collections['V07_P0']
for o in list(col.all_objects):
 if o.get('assembly') in ['P0_lamp_80','P0_lamp_85']:unlink(o)
 if o.name.startswith('V07_bedside_reading'):o.location+=Vector((.10,-.16,-.128))
shade=mat('woven_lampshade',(.72,.66,.53),.85)
nt=shade.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Subsurface Weight'].default_value=.08
for y in [2.722,.552]:
 lathe('bedside_ceramic_base',(1.95,y,.432),[(.001,0),(.083,0),(.09,.035),(.085,.11),(.045,.18),(.028,.20),(.001,.20)],clay)
 curve('lamp_neck',[(1.95,y,.62),(1.95,y,.74)],.007,chrome)
 n=160;v=[]
 for z,r in [(.68,.15),(.88,.105)]:
  for i in range(n):a=i*math.tau/n;rr=r+(.003 if i%2 else -.003);v.append((1.95+rr*math.cos(a),y+rr*math.sin(a),z))
 ob=mesh('pleated_shade',v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],shade);s=ob.modifiers.new('Fabric thickness','SOLIDIFY');s.thickness=.001
 for z,r in [(.68,.15),(.88,.105)]:curve('shade_binding',[(1.95+r*math.cos(i*math.tau/96),y+r*math.sin(i*math.tau/96),z) for i in range(97)],.002,linen)
# Subtle headboard quilting with actual seams, not printed lines.
for y in [1.10,1.42,1.74,2.06,2.38]:curve('headboard_seam',[(1.778,y,.32),(1.778,y,1.11)],.0012,taupe)
# Reduce periodic blanket waves; broad asymmetrical folds and edge droop retained.
for o in col.all_objects:
 if o.type=='MESH' and any(k in o.name for k in ['D_master_throw','D_child_throw']):
  lo,hi=bounds(o)
  for v in o.data.vertices:
   x,y,z=v.co;v.co.z=.65*z+.35*(.67 if 'master' in o.name else .61)+.004*math.sin(x*19+y*7)
# Thin sheers over part of bedroom glazing, within existing curtain tracks.
sheer=mat('sheer_linen',(.80,.77,.68),.9);nt=sheer.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');trans=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.48;nt.links.new(p.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
for name,x0,x1 in [('master',1.98,3.49),('child',6.64,7.54)]:
 nx,nz=90,24;v=[]
 for j in range(nz+1):
  t=j/nz
  for i in range(nx+1):u=i/nx;v.append((x0+(x1-x0)*u,3.155+.018*math.sin(u*math.pi*28)+.007*math.sin(t*5+u*9),.04+t*2.34))
 mesh(name+'_sheer',v,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)],sheer)
# Replace conspicuous flat side of wall artwork in child room with lacquered frame side.
for o in col.all_objects:
 if 'art' in o.name and o.type=='MESH' and o.name.startswith('V07_N'):
  lo,hi=bounds(o)
  if lo[0]>5:o.data.materials.clear();o.data.materials.append(lacquer)
# Physical window fill aimed into rooms; light sources stay outside the existing window plane.
def area(name,pos,aim,energy,size,scene):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=(.88,.94,1);o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();o['status']='photographic_daylight_study_not_fixture'
area('V07_window_master',(2.7,3.5,1.6),(2.6,1.1,.7),160,1.6,bpy.data.scenes['CP_V07_P0'])
area('V07_window_children',(7.1,3.5,1.7),(6.5,1,.6),140,1.4,bpy.data.scenes['CP_V07_P0'])
# Terrace: woven outdoor pillows, lantern and towels; pool structure unchanged.
col=bpy.data.collections['V07_P1']
for i,x in enumerate([2.8,3.5]):cushion('outdoor_sham',(x,-3.06,3.72),(x+.32,-2.90,4.02),sage if i else taupe)
lathe('terrace_tray',(6.77,-3.94,3.636),[(.001,0),(.16,0),(.165,.025),(.158,.027),(.15,.008),(.001,.008)],wood)
lathe('terrace_candle',(6.77,-3.94,3.646),[(.001,0),(.035,0),(.035,.085),(.001,.085)],linen)
for i in range(2):
 ob=lathe('rolled_pool_towel',(6.9,-3.95,3.65),[(.001,0),(.048,0),(.048,.20),(.001,.20)],linen);ob.rotation_euler.y=math.pi/2
 # Geometry is authored in world coordinates: rotate around local centre using matrix instead.
 ob.rotation_euler.y=0
 ob.location.x+=i*.11
# Close-ups supplement the room views; original 24 room cameras retained.
views=json.loads((O/'views.json').read_text())
for ident,room,pos,aim,lens,scene in [('living-detail','Sala — pormenor',(8.9,1.65,3.9),(7.3,.75,3.35),42,'CP_V07_P1'),('suite-detail','Suite — pormenor',(3.55,2.65,1.4),(1.95,1.9,.75),45,'CP_V07_P0')]:
 d=bpy.data.cameras.new('V07_CAM_'+ident);d.lens=lens;o=bpy.data.objects.new(d.name,d);s=bpy.data.scenes[scene];s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();views.append({'id':ident,'room':room,'floor':'P0' if 'suite' in ident else 'P1','camera':o.name,'scene':scene})
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(O/'refinement-report.json').write_text(json.dumps({'added':added,'removed':replaced,'previews_triggered_corrections':['seat boxing','bedside book contact','lamps','curtains','blanket periodicity'],'final_approved':False},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath);print('Refinement saved',len(added),'details')
