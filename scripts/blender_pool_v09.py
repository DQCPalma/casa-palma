"""Client dimensional correction. Run once on v08; v08 stays intact.

Zones are exact client dimensions. Shell thickness is a reversible visual
hypothesis; therefore clear water is smaller than the nominal water zone.
"""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]; O=R/'model/visual-v09';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v09.blend'
assert not target.exists(), 'Do not overwrite a previous production revision'
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v08.blend'
added=[];replaced=[];random.seed(909)
tree=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V09_'"))
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ("mat","mesh","box","curve","lathe","bounds","cushion")],type_ignores=[]),'<authored helpers>','exec'))
col=bpy.data.collections['V08_P1'];archive=bpy.data.collections.new('V09_ARCHIVE_REPLACED');archive.use_fake_user=True
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
 replaced.append(o.name)
for o in list(col.all_objects):
 if o.name.startswith('V08_POOL_'):retire(o)
stone=bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'];linen=bpy.data.materials['V08_V05_C_Linho_areia'];sage=bpy.data.materials['V08_C_sage_textile']
metal=bpy.data.materials['V08_pool_brushed_bronze'];glass=bpy.data.materials['V08_pool_clear_panel'];water=bpy.data.materials['V08_pool_water_clear'];soil=mat('soil',(.035,.025,.013),.95);green=mat('foliage',(.075,.13,.035),.48)
poolcol=bpy.data.collections.new('V09_POOL_CLIENT_LAYOUT');col.children.link(poolcol);col=poolcol
# Outer terrace rectangle, front toward positive Y. Exact nominal subdivision.
L=1.60319;B=-7.93381;F=B+2.60;Z=3.16;t=.08
x=L+.24;split=x+2.40;right=split+1.0;back=B+.60;bottom=Z+.10;top=bottom+.77
box('POOL_base',(x,back,Z),(right,F,bottom),stone,.005)
box('POOL_left_wall',(x,back,bottom),(x+t,F,top),stone,.004)
box('POOL_back_wall',(x,back,bottom),(split,back+t,top),stone,.004)
box('POOL_right_riser',(split-t,back,bottom),(split,F,top),stone,.004)
box('POOL_front_plinth',(x,F-t,bottom),(split,F,bottom+.18),stone,.004)
w=box('POOL_water',(x+t,back+t,bottom+.001),(split-t,F-t,bottom+.72),water,0)
w.data.materials.append(bpy.data.materials['V08_pool_water_interfaces'])
for p in w.data.polygons:p.use_smooth=False;p.material_index=0 if p.normal.z>.5 else 1
panel=box('POOL_glass',(x+t,F-.052,bottom+.18),(split-t,F-.020,top),glass,.001)
for p in panel.data.polygons:p.use_smooth=False
for xx in (x+t-.03,split-t-.025):box('POOL_frame_side',(xx,F-.065,bottom+.15),(xx+.055,F+.008,top+.01),metal,.002)
box('POOL_frame_bottom',(x+t-.03,F-.065,bottom+.15),(split-t+.03,F+.008,bottom+.205),metal,.002)
box('POOL_frame_top',(x+t,F-.046,top-.006),(split-t,F-.025,top+.006),metal,.001)
# External right bench/access strip, now exactly 1m, not submerged in water.
box('POOL_lateral_upper',(split,back,Z),(right,F-1.05,top),stone,.008)
box('POOL_lateral_middle',(split,F-1.05,Z),(right,F-.55,Z+.58),stone,.008)
box('POOL_lateral_seat',(split,F-.55,Z),(right,F,Z+.38),stone,.008)
cushion('POOL_seat_pad',(split+.05,F-.49,Z+.38),(right-.05,F-.05,Z+.48),linen)
cushion('POOL_upper_pad',(split+.05,back+.05,top),(right-.05,F-1.10,top+.09),linen)
# 40cm posterior strip and 20cm planting; no enlargement beyond 2.60m.
box('POOL_rear_platform',(x,B+.20,Z),(right,back,top),stone,.006)
for i in range(3):cushion('POOL_rear_pad_'+str(i),(x+.04+i*.77,B+.23,top),(x+.77+i*.77,back-.03,top+.08),linen)
dark=mat('skimmer_shadow',(.025,.028,.025),.5)
box('POOL_skimmer',(split-t-.003,back+.20,top-.25),(split-t+.006,back+.48,top-.08),dark,.005)
for yy in (back+.19,back+.48):box('POOL_skimmer_rim',(split-t-.012,yy,top-.26),(split-t-.003,yy+.012,top-.07),metal,.001)
for zz in (top-.26,top-.08):box('POOL_skimmer_rim',(split-t-.012,back+.19,zz),(split-t-.003,back+.492,zz+.012),metal,.001)
o=lathe('POOL_underwater_light',(0,0,0),[(0,0),(.045,0),(.051,.006),(.045,.013),(0,.013)],glass);o.rotation_euler.y=-math.pi/2;o.location=(split-t-.002,back+1.12,bottom+.30)
for i in range(13):
 o=lathe('POOL_frame_fastener',(0,0,0),[(0,0),(.0035,0),(.0035,.002),(0,.002)],metal,16);o.rotation_euler.x=math.pi/2;o.location=(x+t+i*(2.40-2*t)/12,F+.009,bottom+.175)
# Soil/planter solids lie completely inside the exact requested bands.
for name,lo,hi in [('left',(L,B,Z),(x,F,Z+.29)),('right',(right,B,Z),(L+3.88,F,Z+.29)),('rear',(x,B,Z),(right,B+.20,top+.10))]:
 box('POOL_planter_'+name,lo,hi,stone,.004)
 box('POOL_soil_'+name,(lo[0]+.025,lo[1]+.025,hi[2]),(hi[0]-.025,hi[1]-.025,hi[2]+.018),soil,0)
 # Authored branching stems and curved leaf meshes, no licensed assets.
 for j in range(15):
  cx=random.uniform(lo[0]+.035,hi[0]-.035);cy=random.uniform(lo[1]+.035,hi[1]-.035);cz=hi[2]+.02;h=random.uniform(.23,.52)
  curve('POOL_plant_stem',[(cx,cy,cz),(cx+.012,cy,cz+h)],.002,green)
  for k in range(8):
   a=random.random()*math.tau;zz=cz+h*(.18+.1*k);ll=random.uniform(.035,.075);dx=math.cos(a);dy=math.sin(a)
   mesh('POOL_leaf',[(cx,cy,zz),(cx+dx*ll*.5-dy*.014,cy+dy*ll*.5+dx*.014,zz+.022),(cx+dx*ll,cy+dy*ll,zz+.014),(cx+dx*ll*.5+dy*.014,cy+dy*ll*.5-dx*.014,zz+.022)],[(0,1,2),(0,2,3)],green)
for o in poolcol.all_objects:o['status']='visual proposal; shell/vertical levels not engineering validated';o['source']='client dimensions 2026-10-25; actual pool photo';o['assembly']='pool_v09'
# Window head fixed, height 60cm; enlarge opaque spandrels. Preserve CAD width.
col=bpy.data.collections['V08_P1'];window_report=[]
for oid in ['P1_V06','P1_V12','P1_V13','P1_V07','P1_V10']:
 obs=[o for o in col.all_objects if o.get('opening_id')==oid]
 for o in obs:
  if o.type!='MESH':continue
  name=o.name
  for v in o.data.vertices:
   p=o.matrix_world@v.co
   if 'spandrel' in name:
    if p.z>3:p.z+=1
   elif 'lintel' in name or 'cassette' in name:pass
   elif 'sill' in name:p.z+=1
   else:p.z=4.15+(p.z-3.15)*.6/1.6
   v.co=o.matrix_world.inverted()@p
  o['sill_above_floor']=1.35;o['head_above_floor']=1.95;o['status']='client 60cm high; top retained; CAD width retained'
 sp=next(o for o in obs if 'spandrel' in o.name);lo,hi=bounds(sp)
 window_report.append(dict(id=oid,width=hi[0]-lo[0],sill=1.35,head=1.95,height=.60))
views=[];s=bpy.data.scenes['CP_V08_TERRACE_DUSK']
def cam(id,pos,aim,lens=45,ortho=None):
 d=bpy.data.cameras.new('V09_CAM_'+id);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.03
 if ortho:d.type='ORTHO';d.ortho_scale=ortho
 views.append(dict(id=id,room='Piscina e terraco',floor='Terrace',scene=s.name,camera=o.name,status='preview'))
cam('pool-front',(5.9,-1.5,5.6),(3.55,-6.65,3.85),45)
cam('pool-top',(3.54319,-6.63381,10),(3.54319,-6.63381,3.16),45,4.7)
cam('pool-detail',(5.45,-3.7,4.9),(3.8,-6.2,3.65),45)
# Existing interior camera supplies a fourth preview of the reduced windows.
old=json.loads((R/'model/visual-v08/views.json').read_text());v=next(v for v in old if v['id']=='kitchen-a');views.append(v)
(O/'views.json').write_text(json.dumps(views,indent=2))
report=dict(terrace=[3.88,2.60],cross_bands=[.24,2.40,1,.24],depth_bands=[.20,.40,2],original_pool_nominal=[3,2],original_right_strip=.60,added_right_strip=.40,water_zone_nominal=[2.4,2],shell_thickness_hypothesis=t,clear_water_model=[2.4-2*t,2-2*t],dimension_conflict='Exact external 3x2 and clear water2.4x2 plus60cm strip cannot include nonzero shell. Exact zones retained; shell reduces clear water. Needs fabrication drawing.',vertical_status='retained provisional levels, step heights visual proposal',windows=window_report,archived_count=len(replaced),new_objects=len(added))
(O/'geometry.json').write_text(json.dumps(report,indent=2))
s.camera=bpy.data.objects['V09_CAM_pool-front']
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print(json.dumps(report))
