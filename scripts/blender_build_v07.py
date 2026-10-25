"""Authored geometry refinement from v06. No photographic assets or shell edits."""
import bpy,bmesh,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v07';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v07.blend'
if target.exists():raise RuntimeError('v07 already exists; use an explicit refinement script')
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v06.blend'
random.seed(707)
def signature(o):
 return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],list(map(tuple,o.matrix_world)))).encode()).hexdigest()
protected={o.name.replace('V06','V07'):signature(o) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('V06_CAD_','V06_ROOF_','V06_POOL_'))}
for blocks in [bpy.data.objects,bpy.data.collections,bpy.data.materials,bpy.data.scenes]:
 for d in blocks:
  if 'V06' in d.name:d.name=d.name.replace('V06','V07')
views=json.loads((R/'model/visual-v06/views.json').read_text(encoding='utf-8'))
for v in views:
 v['scene']=v['scene'].replace('V06','V07');v['camera']=v['camera'].replace('V06','V07')
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
col=bpy.data.collections['V07_P1'];added=[];replaced=[]
def mat(name,color,rough=.5,metal=0):
 m=bpy.data.materials.new('V07_'+name);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;m['status']='authored_visual_proposal';return m
linen=bpy.data.materials['V07_V05_C_Linho_areia'];sage=bpy.data.materials['V07_C_sage_textile'];taupe=bpy.data.materials['V07_C_taupe_textile'];wood=bpy.data.materials['V07_C_walnut_furniture'];lacquer=bpy.data.materials['V07_V05_A_MDF_hidrofugo_lacado'];chrome=bpy.data.materials['V07_A_chrome_fittings']
porcelain=mat('porcelain_tableware',(.7,.67,.59),.24);ink=mat('ink',(.022,.028,.024),.45);paper=mat('paper',(.68,.65,.57),.85);clay=mat('clay',(.29,.18,.115),.65);amber=mat('amber_glaze',(.15,.065,.026),.18)
def mesh(name,verts,faces,m):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new('V07_'+name,me);col.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=True
 o['status']='decorative_proposal';o['source']='authored procedural geometry; no third-party asset';added.append(o.name);return o
def curve(name,pts,r,m):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2;s=d.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new('V07_'+name,d);col.objects.link(o);d.materials.append(m);o['status']='decorative_proposal';added.append(o.name);return o
def box(name,lo,hi,m,r=.002):
 x,y,z=lo;X,Y,Z=hi;o=mesh(name,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 if r:b=o.modifiers.new('Manufactured edge','BEVEL');b.width=r;b.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def lathe(name,c,profile,m,n=64):
 v=[(c[0]+r*math.cos(i*math.tau/n),c[1]+r*math.sin(i*math.tau/n),c[2]+z) for r,z in profile for i in range(n)]
 return mesh(name,v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)],m)
def bounds(o):
 vs=[o.matrix_world@Vector(v) for v in o.bound_box];return [min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]
def unlink(o):
 replaced.append(o.name)
 for c in list(o.users_collection):c.objects.unlink(o)
def cushion(name,lo,hi,m):
 # Two sewn parametric cloth surfaces: flat seam, bulged centre, shallow gathered wrinkles.
 size=[hi[i]-lo[i] for i in range(3)];thin=min(range(3),key=lambda i:size[i]);axes=[i for i in range(3) if i!=thin];n=40;vs=[]
 for side in [-1,1]:
  for j in range(n+1):
   v=-1+2*j/n
   for i in range(n+1):
    u=-1+2*i/n;edge=(max(0,1-u*u)*max(0,1-v*v))**.43
    p=[(lo[k]+hi[k])/2 for k in range(3)];p[axes[0]]+=u*size[axes[0]]*.5*(1-.035*abs(v)**8);p[axes[1]]+=v*size[axes[1]]*.5*(1-.035*abs(u)**8)
    wrinkles=.012*math.sin(u*37+v*5)*math.exp(-((abs(v)-.82)/.16)**2)+.008*math.sin(v*43)*math.exp(-((abs(u)-.85)/.12)**2)
    p[thin]+=side*size[thin]*.5*(.06+.94*edge)+wrinkles*edge;vs.append(p)
 count=(n+1)**2;fs=[]
 for side in range(2):
  off=side*count
  for j in range(n):
   for i in range(n):
    a=off+j*(n+1)+i;fs.append((a,a+1,a+n+2,a+n+1))
 rim=list(range(n+1))+[j*(n+1)+n for j in range(1,n+1)]+[n*(n+1)+i for i in range(n-1,-1,-1)]+[j*(n+1) for j in range(n-1,0,-1)]
 for a,b in zip(rim,rim[1:]+rim[:1]):fs.append((a,b,b+count,a+count))
 o=mesh(name,vs,fs,m);pts=[tuple((Vector(vs[i])+Vector(vs[i+count]))*.5) for i in rim];curve(name+'_welt',pts+[pts[0]],.0016,m);return o
# Replace cushion blocks with shaped, sewn fabric; retain bounding envelopes.
for floor in ['P0','P1']:
 col=bpy.data.collections['V07_'+floor]
 for o in list(col.all_objects):
  if o.type!='MESH':continue
  nm=o.name.lower();issoft=any(k in nm for k in ['pillow','sofa_seat','sofa_backcushion','sofa_sage','sofa_taupe','d_chaise'])
  issoft=issoft or (o.get('assembly') in ['P1_lounge','P1_benchL'] and any('linen' in m.name.lower() for m in o.data.materials if m))
  if issoft:
   lo,hi=bounds(o);m=o.data.materials[0];cushion('sewn_'+o.name,lo,hi,m);unlink(o)
 for o in list(col.all_objects):
  if o.type=='CURVE' and 'piping' in o.name:unlink(o)
# Textile microstructure in physical object coordinates. Existing builder finish categories unchanged.
for m in [linen,sage,taupe,bpy.data.materials['V07_PILOT_linen']]:
 nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.8;p.inputs['Sheen Weight'].default_value=.28
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=850;tex.inputs['Detail'].default_value=2
 b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.22;b.inputs['Distance'].default_value=.00022;nt.links.new(tex.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
 m['status']='provisional_visual_match'
# Directional grain for loose timber furniture, never substitute interior riga with oak.
for m in [wood,bpy.data.materials['V07_PILOT_oak']]:
 nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');tc=nt.nodes.new('ShaderNodeTexCoord');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(45,2,45);nt.links.new(tc.outputs['Generated'],scale.inputs[0]);noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3;noise.inputs['Detail'].default_value=4;nt.links.new(scale.outputs[0],noise.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.065,.026,.009,1);ramp.color_ramp.elements[1].color=(.30,.16,.07,1);nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.36
 b=nt.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00025;b.inputs['Strength'].default_value=.16;nt.links.new(noise.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
# Remove repeated dummy books. Rebuild bound books with page block, spine and covers.
for floor in ['P0','P1']:
 col=bpy.data.collections['V07_'+floor]
 for o in list(col.all_objects):
  if o.name.startswith('V07_D_book'):unlink(o)
def book(name,c,w=.22,d=.16,h=.025,m=sage):
 x,y,z=c;box(name+'_pages',(x-w/2+.004,y-d/2+.003,z+.002),(x+w/2-.003,y+d/2-.003,z+h-.002),paper,.0008)
 for zz in [z,z+h-.002]:box(name+'_cover',(x-w/2,y-d/2,zz),(x+w/2,y+d/2,zz+.002),m,.001)
 box(name+'_spine',(x-w/2,y-d/2,z),(x-w/2+.004,y+d/2,z+h),m,.001)
 for i in range(1,7):curve(name+'_page',[(x+w/2-.002,y-d/2+.005,z+h*i/7),(x+w/2-.002,y+d/2-.005,z+h*i/7)],.00018,taupe)
def cup(name,c):
 lathe(name,c,[(.001,0),(.031,0),(.034,.005),(.039,.081),(.035,.083),(.031,.009),(.001,.009)],porcelain)
 curve(name+'_handle',[(c[0]+.037+.024*math.sin(t),c[1],c[2]+.043+.027*math.cos(t)) for t in [i*math.pi/24 for i in range(25)]],.004,porcelain)
col=bpy.data.collections['V07_P1']
book('coffee_book',(8.24,.55,3.187),.25,.19,.028,taupe);book('coffee_book2',(8.26,.54,3.215),.21,.16,.02,linen)
lathe('coffee_bowl',(8.25,.88,3.187),[(.001,0),(.04,0),(.07,.045),(.067,.048),(.035,.01),(.001,.01)],clay)
# Dining: ceramics, clear glass and woven napkins, not repeated blocks.
clear=mat('table_glass',(.98,.98,.98),.06);p=next(n for n in clear.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.46
for j,y in enumerate([.86,1.88]):
 for x in [5.12,5.56]:
  lathe('dinner_plate',(x,y,3.597),[(.001,0),(.075,0),(.105,.008),(.106,.016),(.09,.015),(.065,.006),(.001,.006)],porcelain)
  lathe('tumbler',(x,y+.17,3.598),[(.001,0),(.027,0),(.03,.092),(.028,.093),(.025,.005),(.001,.005)],clear)
  box('folded_napkin',(x-.045,y-.05,3.616),(x+.045,y+.05,3.626),linen,.004)
lathe('dining_vase',(5.34,1.37,3.597),[(.001,0),(.065,0),(.085,.10),(.06,.18),(.035,.25),(.03,.25),(.032,.18)],clay)
for i in range(5):
 a=i*2.399;curve('vase_branch',[(5.34,1.37,3.78),(5.34+.09*math.cos(a),1.37+.09*math.sin(a),4.02),(5.34+.13*math.cos(a),1.37+.13*math.sin(a),4.13+i*.015)],.0018,wood)
# Kitchen individual door skins and recessed handle profiles within existing cabinet edge.
for i in range(7):
 y=-.42+i*.625;box('kitchen_door_'+str(i),(2.331,y,2.91),(2.349,y+.619,3.61),lacquer,.002)
 curve('kitchen_pull_'+str(i),[(2.355,y+.12,3.59),(2.355,y+.49,3.59)],.004,chrome)
# Counter accessories with correct supporting Z.
box('cutting_board',(1.80,2.65,3.726),(2.22,2.93,3.746),wood,.02)
lathe('utensil_crock',(1.90,3.30,3.726),[(.001,0),(.055,0),(.058,.14),(.05,.145),(.048,.015),(.001,.015)],clay)
for i in range(5):curve('wooden_utensil',[(1.90+i*.008,3.30,3.74),(1.88+i*.015,3.28+i*.009,4.00)],.004,wood)
cup('kitchen_cup',(2.12,2.30,3.726));lathe('kitchen_saucer',(2.12,2.30,3.726),[(.001,0),(.06,0),(.065,.008),(.05,.01),(.001,.004)],porcelain)
# Secondary details at actual surfaces: soap, towels and trays.
for floor,cx,cy,z in [('P0',3.76,-.89,.82),('P0',8.40,1.60,.82),('P1',3.82,-1.78,3.62)]:
 col=bpy.data.collections['V07_'+floor];lathe('soap_bottle',(cx,cy,z),[(.001,0),(.025,0),(.027,.09),(.013,.10),(.013,.12),(.001,.12)],amber);curve('soap_pump',[(cx,cy,z+.12),(cx,cy,z+.14),(cx+.028,cy,z+.14)],.003,chrome)
# Bedding: add smaller secondary shams, retain mattresses and circulation.
col=bpy.data.collections['V07_P0']
for y in [1.15,1.94]:cushion('master_decorative_sham',(2.03,y,.70),(2.18,y+.36,1.04),sage)
book('bedside_reading',(1.96,2.72,.56),.17,.12,.022,taupe)
# Children's loose toys placed away from crib and walking gap.
for i in range(4):
 x=5.37+(i%2)*.09;y=.68+(i//2)*.09;box('child_wood_block',(x,y,.02),(x+.075,y+.075,.095),sage if i%2 else wood,.008)
book('child_picture_book',(5.48,1.10,.02),.20,.16,.018,sage)
# Fine rug pile: real curved strands restricted to existing rug footprints, single curve data.
for floor in ['P0','P1']:
 col=bpy.data.collections['V07_'+floor]
 for rug in list(col.all_objects):
  if rug.type!='MESH' or 'rug' not in rug.get('assembly','').lower():continue
  lo,hi=bounds(rug);d=bpy.data.curves.new('woven_pile','CURVE');d.dimensions='3D';d.bevel_depth=.0007;d.bevel_resolution=0;d.resolution_u=1
  for i in range(11000):
   x=random.uniform(lo[0]+.025,hi[0]-.025);y=random.uniform(lo[1]+.025,hi[1]-.025);z=hi[2];s=d.splines.new('POLY');s.points.add(2)
   for p,v in zip(s.points,[(x,y,z,1),(x+.002,y,z+.006+random.random()*.004,1),(x+.004,y+.001,z+.004,1)]):p.co=v
  ob=bpy.data.objects.new('V07_woven_rug_pile',d);col.objects.link(ob);d.materials.append(linen);added.append(ob.name)
# More natural leaf reflections, subtle object-to-object colour variation.
for m in list(bpy.data.materials):
 if not m.name.startswith('V07') or 'door' in m.name.lower() or not any(k in m.name.lower() for k in ['leaf','folha']):continue
 if not m.use_nodes:continue
 nt=m.node_tree;p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not p:continue
 p.inputs['Roughness'].default_value=.43;p.inputs['Subsurface Weight'].default_value=.06
 info=nt.nodes.new('ShaderNodeObjectInfo');ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.018,.045,.009,1);ramp.color_ramp.elements[1].color=(.13,.20,.055,1);nt.links.new(info.outputs['Random'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
# Controlled lighting; retain source positions, reduce uniform studio fill.
for scene in bpy.data.scenes:
 if 'V07' not in scene.name:continue
 scene.view_settings.exposure=.15
 for o in scene.objects:
  if o.type=='LIGHT' and o.name.startswith('V07') and not o.get('v07_light_refined'):
   o.data.energy*=.65;o['v07_light_refined']=True
 if scene.world:
  scene.world=scene.world.copy()
  for n in scene.world.node_tree.nodes:
   if n.type=='TEX_SKY':n.sun_size=math.radians(1.4)
for name,sha in protected.items():assert signature(bpy.data.objects[name])==sha,name
(O/'geometry-check.json').write_text(json.dumps({'unchanged_protected_meshes':protected,'count':len(protected),'architecture_approved':False,'source':'v06','no_photographic_assets':True},indent=2)+'\n')
(O/'build-report.json').write_text(json.dumps({'added':added,'replaced':replaced,'status':'visual_study','original_mesh_designs':True},indent=2)+'\n')
bpy.context.window.scene=bpy.data.scenes['CP_V07_P1'];bpy.ops.wm.save_as_mainfile(filepath=str(target));print('Saved v07',len(added),'details',len(replaced),'replacements;',len(protected),'protected meshes unchanged')
