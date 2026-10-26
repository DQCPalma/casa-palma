"""Reference-led suite furniture; run in v16 after importing free Poliigon 7827/7760.
Photo is a visual reference, never a measurement. Existing architecture untouched.
"""
import bpy,bmesh,ast,math,random,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v17';O.mkdir(exist_ok=True)
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v16.blend'
target=R/'model/blender/Casa_Palma_Master_v17.blend';assert not target.exists()
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
col=bpy.data.collections.new('V17_SUITE_REFERENCE');bpy.data.collections['V08_P0'].children.link(col)
archive=bpy.data.collections.new('V17_REPLACED_SUITE');archive.use_fake_user=True
added=[];random.seed(1717)
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V17_'").replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.002*math.sin(v*43)')
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds','cushion')],type_ignores=[]),'<helpers>','exec'))
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
for o in list(bpy.data.collections['V08_P0'].all_objects):
 if o.get('assembly') in ('suite_bed_headboard','bedside_0.55','bedside_2.74') or any(k in o.name for k in ('master_mattress','master_duvet','master_throw','master_pillow','master_decorative_sham','bedside_reading','bedside_ceramic_base')) or o.name in ('V08_woven_rug_pile','V08_N0072_P0_rug_89'):retire(o)
fabric=bpy.data.materials['Poliigon_BoucleFabricBubbly_7827_4K'];wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K']
ivory=mat('ivory_cotton',(.74,.69,.59),.82);taupe=mat('taupe_woven',(.27,.20,.13),.93);plaster=mat('art_plaster',(.49,.40,.28),.9)
for material,scale,strength in ((ivory,240,.12),(taupe,180,.24),(plaster,75,.3)):
 n=material.node_tree.nodes;l=material.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=strength;b.inputs['Distance'].default_value=.002;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
# Metric face-projected UVs, preserving texture size rather than stretching per object.
def uv(o,period=.6):
 if o.type!='MESH':return
 me=o.data;uv=me.uv_layers.new(name='MetricUV') if not me.uv_layers else me.uv_layers.active
 for p in me.polygons:
  axis=max(range(3),key=lambda i:abs(p.normal[i]));axes=[i for i in range(3) if i!=axis]
  for li in p.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(v[axes[0]]/period,v[axes[1]]/period)
# Bed: same floor footprint, rounded upholstered headboard and base.
box('bed_base',(1.70,.84,.07),(3.71,2.48,.32),fabric,.065)
box('headboard',(1.66,.78,.12),(1.86,2.54,1.27),fabric,.09)
cushion('mattress',(1.85,.88,.31),(3.65,2.44,.52),ivory)
# Draped duvet surface with actual folded edges and gentle gathering.
verts=[];faces=[];nx=75;ny=65
for i in range(nx+1):
 x=1.98+1.77*i/nx
 for j in range(ny+1):
  y=.82+1.68*j/ny;edge=min(y-.82,2.50-y);z=.57-.19*math.exp(-max(0,edge)/.035)-.19*math.exp(-(3.75-x)/.045)
  z+=.012*math.sin(x*29+y*6)+.006*math.sin(y*41+x*11);verts.append((x,y,z))
for i in range(nx):
 for j in range(ny):a=i*(ny+1)+j;faces.append((a,a+1,a+ny+2,a+ny+1))
o=mesh('duvet_draped',verts,faces,ivory);o.modifiers.new('Fabric thickness','SOLIDIFY').thickness=.004
for cy in (1.25,2.06):
 cushion('sleep_pillow',(1.86,cy-.34,.53),(2.18,cy+.34,.91),ivory)
 cushion('taupe_pillow',(2.10,cy-.28,.53),(2.27,cy+.28,.88),taupe)
cushion('lumbar_pillow',(2.27,1.31,.55),(2.45,2.01,.73),taupe)
# Blanket across foot with gravity drop at both edges and fringe.
vs=[];fs=[]
for i in range(31):
 x=2.92+.48*i/30
 for j in range(81):
  y=.69+1.94*j/80;z=.62-.42*max(0,(.88-y)/.19,(y-2.44)/.19);z+=.014*math.sin(i*.7+j*.2);vs.append((x,y,z))
for i in range(30):
 for j in range(80):a=i*81+j;fs.append((a,a+1,a+82,a+81))
mesh('blanket',vs,fs,taupe)
for j in range(55):
 x=2.92+j*.48/54
 for y in (.69,2.63):curve('blanket_fringe',[(x,y,.20),(x+.004,y,.14),(x+.008,y,.10)],.0016,taupe)
# Two three-drawer oak bedside tables.
for cy in (.55,2.76):
 box('nightstand_plinth',(1.78,cy-.21,.02),(2.20,cy+.21,.09),wood,.003)
 box('nightstand_case',(1.75,cy-.23,.09),(2.24,cy+.23,.52),wood,.005)
 for j in range(3):box('nightstand_drawer',(2.24,cy-.223,.10+j*.137),(2.26,cy+.223,.229+j*.137),wood,.002)
# Bench, 1.2m wide with timber sled feet and sewn bouclé cushion.
for y in (1.08,2.08):box('bench_sled',(3.77,y,.025),(4.10,y+.15,.35),wood,.01)
cushion('bench_cushion',(3.75,1.04,.32),(4.12,2.26,.49),fabric)
# Compact dresser against the actual east wall; drawers face the bed.
box('dresser_plinth',(4.76,.48,.02),(5.00,1.83,.09),wood,.003)
box('dresser_carcass',(4.70,.43,.09),(5.02,1.88,.79),wood,.005)
for j in range(3):
 for k in range(2):box('dresser_drawer',(4.68,.438+k*.722,.11+j*.218),(4.70,1.146+k*.722,.319+j*.218),wood,.002)
# Curved tub chair: continuous upholstered U shell, not intersecting box arms.
cx=4.60;cy=2.44
vs=[];fs=[];n=80
for j in range(n+1):
 a=-.15+math.pi*1.10*j/n
 for r,z in ((.29,.18),(.40,.18),(.40,.65),(.34,.76),(.27,.65),(.27,.37)):
  vs.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
for j in range(n):
 for k in range(6):a=j*6+k;b=j*6+(k+1)%6;fs.append((a,b,b+6,a+6))
fs.extend([tuple(range(5,-1,-1)),tuple(n*6+k for k in range(6))]);o=mesh('chair_curved_shell',vs,fs,fabric);sub=o.modifiers.new('Soft upholstered shell','SUBSURF');sub.levels=2
box('chair_shadow_plinth',(4.34,2.22,.02),(4.84,2.72,.12),wood,.04)
cushion('chair_seat',(4.30,2.16,.12),(4.88,2.72,.41),fabric)
# Abstract framed relief above headboard; original geometry inspired by reference.
box('art_frame',(1.64,.93,1.47),(1.70,2.39,2.31),wood,.004)
box('art_plaster',(1.70,.95,1.49),(1.713,2.37,2.29),plaster,.002)
for j in range(9):
 pts=[(1.715+.0015*math.sin(i*.8+j),.97+1.38*i/50,1.53+j*.078+.018*math.sin(i*.27+j)) for i in range(51)];curve('art_relief',pts,.0018,plaster)
# Real woven loops under bed, consistent millimetre scale.
box('rug_backing',(1.76,.33,.012),(4.27,2.94,.025),taupe,.009)
cv=bpy.data.curves.new('V17_rug_loops','CURVE');cv.dimensions='3D';cv.bevel_depth=.0023;cv.bevel_resolution=1
for i in range(145):
 for j in range(151):
  x=1.78+i*.017;y=.35+j*.017;h=.005+random.random()*.003;s=cv.splines.new('POLY');s.points.add(4)
  for p,co in zip(s.points,[(x,y,.027),(x+.003,y+.003,.027+h),(x+.007,y+.006,.029+h),(x+.011,y+.009,.027+h),(x+.014,y+.011,.027)]):p.co=(*co,1)
o=bpy.data.objects.new('V17_rug_loops',cv);col.objects.link(o);cv.materials.append(ivory);added.append(o.name)
for name in added:
 o=bpy.data.objects[name];o['reference']='suite principal.png';o['status']='visual interpretation, proposed furniture dimensions';uv(o,.5 if o.active_material==fabric else 1.4)
# Preserve external licensed textures; no redistribution in Git.
views=[v for v in json.loads((R/'model/visual-v15/views.json').read_text()) if v['id'] in ('suite-a','suite-b')]
(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'materials.json').write_text(json.dumps({'poliiigon_assets':[{'id':7827,'material':fabric.name,'resolution':'4K','cost_credits':0},{'id':7760,'material':wood.name,'resolution':'4K','cost_credits':0}],'textures':'External licensed Poliigon Library; not redistributed','reference':'E:/OneDrive/GD1/Casa Alvalade/Fotos modelo/suite principal.png','furniture_dimensions':'proposed, not measured from photo','nominal_bench_dresser_gap_m':.56},indent=2))
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('Saved v17 with',len(added),'new objects; Poliigon materials applied')
