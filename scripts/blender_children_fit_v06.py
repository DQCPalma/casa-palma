"""Remove inherited bed/crib overlap with reversible loose-furniture proposal."""
import bpy,json,ast,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];col=bpy.data.collections['V06_P0'];added=[]
import bmesh
tree=ast.parse((ROOT/'scripts/blender_build_v06.py').read_text(encoding='utf-8-sig'));exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['mesh','box','curve']],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['V06_C_walnut_furniture'];linen=bpy.data.materials['V06_V05_C_Linho_areia']
for o in list(col.all_objects):
 if o.get('assembly')=='P0_crib':
  for c in list(o.users_collection):c.objects.unlink(o)
 if o.name.startswith(('V06_D_child_base','V06_D_child_mattress','V06_D_child_headboard','V06_D_child_duvet','V06_D_child_throw','V06_D_child_pillow')) and not o.get('v06_clearance_adjusted'):
  o.location.x-=.55;o['v06_clearance_adjusted']='Loose bed shifted -0.55m X; no architecture moved'
x0,x1,y0,y1=7.08,7.78,.98,2.34
box('crib_base',(x0,y0,.15),(x1,y1,.22),wood,.025);box('crib_mattress',(x0+.035,y0+.035,.22),(x1-.035,y1-.035,.34),linen,.035)
for x in [x0+.015,x1-.015]:
 for y in [y0+.015,y1-.015]:box('crib_post',(x-.018,y-.018,.03),(x+.018,y+.018,.92),wood,.009)
 for z in [.40,.90]:curve('crib_rail',[(x,y0,z),(x,y1,z)],.018,wood)
 for i in range(1,23):y=y0+(y1-y0)*i/23;curve('crib_spindle',[(x,y,.4),(x,y,.89)],.009,wood)
for y in [y0+.015,y1-.015]:
 for z in [.4,.9]:curve('crib_end',[(x0,y,z),(x1,y,z)],.018,wood)
 for i in range(1,11):x=x0+(x1-x0)*i/11;curve('crib_end_spindle',[(x,y,.4),(x,y,.89)],.009,wood)
(ROOT/'model/visual-v06/children-layout-study.json').write_text(json.dumps({'source_issue':'Inherited bed and crib bounding boxes overlap','bed_x_shift_m':-.55,'proposed_crib_outer_m':[.70,1.36],'nominal_bed_crib_gap_m':7.08-(7.04-.55),'status':'loose_furniture_proposal_not_product_safety_certification'},indent=2)+'\n',newline='\n')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
