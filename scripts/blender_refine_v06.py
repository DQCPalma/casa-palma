"""Visual QA corrections after first 24 previews; keep source geometry intact."""
import bpy,bmesh,json,math,ast,random
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/visual-v06';added=[];col=bpy.data.collections['V06_P0'];replaced=[]
# Reuse authored geometry helpers without running the builder again.
tree=ast.parse((ROOT/'scripts/blender_build_v06.py').read_text(encoding='utf-8-sig'));wanted=['mesh','box','curve','basin','light']
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted],type_ignores=[]),'<geometry helpers>','exec'))
ceramic=bpy.data.materials['V06_A_sanitary_porcelain'];chrome=bpy.data.materials['V06_A_chrome_fittings'];mirror=bpy.data.materials['V06_A_mirror'];linen=bpy.data.materials['V06_V05_C_Linho_areia'];stone=bpy.data.materials['V06_V05_A_Pedra_sinterizada_tipo_Neolith'];lacquer=bpy.data.materials['V06_V05_A_MDF_hidrofugo_lacado'];sage=bpy.data.materials['V06_C_sage_textile'];taupe=bpy.data.materials['V06_C_taupe_textile'];wood=bpy.data.materials['V06_C_walnut_furniture']
# Upper floor and roof remain present above the stair, instead of an exposed sky.
s=bpy.data.scenes['CP_V06_P0']
for name in ['V06_P1','V06_ROOF_PARAMETRIC']:
 if name not in s.collection.children:s.collection.children.link(bpy.data.collections[name])
box('P0_WC_ceiling',(9.75,1.332,2.50),(11.12,3.572,2.53),bpy.data.materials['V06_V05_A_Gesso_cartonado'],0)
# Remove duplicated old basins; retain CAD-centred new basins and align taps.
for f,assembly,cx,cy,back in [('P0','P0_fitting_215',3.506,-.876,1),('P0','P0_fitting_192',8.652,1.590,-1),('P1','P1_fitting_514',3.5587,-1.7801,-1)]:
 col=bpy.data.collections['V06_'+f];floor=0 if f=='P0' else 2.8
 for o in list(col.all_objects):
  if o.type!='MESH' or o.get('assembly')!=assembly:continue
  bb=[o.matrix_world@Vector(v) for v in o.bound_box];zlo=min(v.z for v in bb)-floor;zhi=max(v.z for v in bb)-floor
  if (.80<zlo<.82 and zhi<.95) or (.87<zlo<1.12 and zhi<1.15):
   for cc in list(o.users_collection):cc.objects.unlink(o)
  elif zlo>1:
   o.data.materials.clear();o.data.materials.append(mirror)
  elif .77<zlo<.80:o.data.materials.clear();o.data.materials.append(stone)
  elif zlo<.4:o.data.materials.clear();o.data.materials.append(lacquer)
 y=cy+back*.20;curve(assembly+'_tap',[(cx,y,floor+.83),(cx,y,floor+1.11),(cx,cy,floor+1.11)],.012,chrome)
# Suspended WC forms retain source envelope, replace floor-standing-looking cistern proxies.
for f,a,cx,cy,back in [('P0','P0_fitting_223',2.68,-.978,1),('P0','P0_fitting_200',9.59,1.72,-1),('P1','P1_fitting_509',2.93,-1.70,-1)]:
 col=bpy.data.collections['V06_'+f];floor=0 if f=='P0' else 2.8
 for o in list(col.all_objects):
  if o.get('assembly')==a:
   for cc in list(o.users_collection):cc.objects.unlink(o)
 o=box(a+'_suspended_body',(cx-.19,cy-.29,floor+.24),(cx+.19,cy+.29,floor+.46),ceramic,.10)
 box(a+'_seat',(cx-.205,cy-.30,floor+.45),(cx+.205,cy+.30,floor+.50),ceramic,.065)
 box(a+'_flush_plate',(cx-.105,cy+back*.31-.006,floor+.95),(cx+.105,cy+back*.31+.006,floor+1.10),chrome,.008)
# Thin sintered-stone wall finish in shower zones only; architecture is not moved.
col=bpy.data.collections['V06_P0'];box('master_shower_lining',(1.626,-2.10,.02),(1.634,-.68,2.43),stone,.001);box('child_shower_lining',(10.955,1.34,.02),(10.963,3.08,2.43),stone,.001)
col=bpy.data.collections['V06_P1'];box('social_shower_lining',(1.710,-1.99,2.82),(1.718,-.74,4.78),stone,.001)
# Improve textiles: avoid throw/duvet surface intersections and faceted bevel shading.
for name in ['V06_D_master_throw','V06_D_child_throw','V06_D_sofa_throw']:
 o=bpy.data.objects[name];o.location.z+=.035
for f in ['P0','P1']:
 for o in bpy.data.collections['V06_'+f].all_objects:
  if o.type=='MESH' and o.name.startswith('V06_D_') and any(m.type=='BEVEL' for m in o.modifiers):
   for p in o.data.polygons:p.use_smooth=True
   mod=o.modifiers.new('Weighted manufactured normals','WEIGHTED_NORMAL');mod.keep_sharp=True
# Original abstract art, physically mounted; no generated conceptual image.
col=bpy.data.collections['V06_P0']
for tag,x,y0,y1,z0,z1 in [('master',1.695,1.04,2.23,1.38,1.97),('child',5.185,.84,2.18,1.23,1.72)]:
 box(tag+'_art_ground',(x,y0,z0),(x+.004,y1,z1),linen,0)
 for k in range(3):
  cy=y0+(y1-y0)*(.23+k*.25);cz=z0+(z1-z0)*(.48+.13*math.sin(k));ry=(y1-y0)*.16;rz=(z1-z0)*.32;v=[(x+.006+k*.001,cy,cz)]+[(x+.006+k*.001,cy+ry*math.cos(i*math.tau/64),cz+rz*math.sin(i*math.tau/64)) for i in range(64)];mesh(tag+'_art_shape',v,[(0,i+1,(i+1)%64+1) for i in range(64)],sage if k%2 else taupe)
# Bedside light sources correspond to existing lamps rather than only studio fill.
for y in [.55,2.72]:light(bpy.data.scenes['CP_V06_P0'],'bedside_'+str(y),(1.95,y,.8),(2.5,y,.5),3,.18,(1,.69,.40))
# Replace the old plant blobs in master with a copied detailed, independent plant assembly.
col=bpy.data.collections['V06_P0']
for o in list(col.all_objects):
 if o.get('assembly')=='P0_plant_106':
  for cc in list(o.users_collection):cc.objects.unlink(o)
for o in list(bpy.data.collections['V06_P1'].all_objects):
 if 'DETAIL_P1_plant_458' in o.name or o.get('assembly')=='P1_plant_458':
  n=o.copy();n.data=o.data.copy();n.name='V06_MASTER_PLANT_'+o.name;n.location+=Vector((-.02,-.6,-2.8));col.objects.link(n)
bpy.context.window.scene=bpy.data.scenes['CP_V06_P1'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
(OUT/'visual-qa-corrections.json').write_text(json.dumps({'issues_fixed':['duplicated basin meshes','non-reflective mirror proxies','generic WC cistern blocks','missing ceiling over children WC','upper floor absent in P0 stair shot','cloth intersections','bevel faceting','blank artwork','master plant blobs'],'still_pending':['CAD wall gaps/door reveal detailing','stair landing and headroom','product selections and exact fixture fittings','pool structural design'],'added_details':added},indent=2)+'\n',newline='\n')
print('Visual QA corrections saved')
