"""Remove basin/cabinet intersection and refine ceramic envelopes."""
import bpy,bmesh,ast,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];added=[]
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V27_'").replace('wrinkles=.012*','wrinkles=.002*'))
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','curve','lathe')],type_ignores=[]),'<helpers>','exec'))
white=bpy.data.materials['V08_A_sanitary_porcelain'];chrome=bpy.data.materials['V08_A_chrome_fittings'];archive=bpy.data.collections['V27_REPLACED_BATHROOM_DETAILS'];wood=next(m for m in bpy.data.materials if 'WoodVeneerOak_7760' in m.name)
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
rooms=json.loads((R/'model/visual-v27/verification.json').read_text())['rooms']
for r,body,cx,cy,a in zip(rooms,['V15_vanity_case.001','V15_vanity_case','V15_vanity_case.002'],[2.68,9.59,2.93],[-.978,1.72,-1.70],['P0_fitting_223','P0_fitting_200','P1_fitting_509']):
 bpy.context.window.scene=bpy.data.scenes['CP_V08_'+r['floor']];bpy.context.view_layer.update();col=bpy.data.collections['V27_WC_'+r['id']];z=r['z'];x=(r['x']+r['X'])/2;y=(r['y']+r['Y'])/2
 cutter=box('basin_void',(x-.225,y-.155,z+.72),(x+.225,y+.155,z+.90),white,0);cutter.hide_render=True;cutter.display_type='WIRE'
 mod=bpy.data.objects[body].modifiers.new('Integrated basin clearance','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
 cutter.hide_set(True)
 for o in list(bpy.context.scene.objects):
  if a in o.name and ('suspended_body' in o.name or '_seat' in o.name):retire(o)
 # Rounded ceramic shell, closed lid: detailed visible external geometry, not a plumbing product.
 profiles=[(.09,.16,.24),(.14,.23,.25),(.185,.285,.32),(.19,.29,.43),(.18,.28,.455)]
 vs=[];N=64
 for w,d,h in profiles:
  for i in range(N):
   t=math.tau*i/N;vs.append((cx+w*math.copysign(abs(math.cos(t))**.8,math.cos(t)),cy+d*math.copysign(abs(math.sin(t))**.8,math.sin(t)),z+h))
 fs=[tuple(range(N-1,-1,-1))]+[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(len(profiles)-1) for i in range(N)]+[tuple(range((len(profiles)-1)*N,len(profiles)*N))]
 mesh('wallhung_ceramic',vs,fs,white)
 lid=box('softclose_lid',(cx-.195,cy-.295,z+.455),(cx+.195,cy+.295,z+.49),white,.075)
 for dx in [-.09,.09]:lathe('hinge',(cx+dx,cy+r['front']*-.23,z+.45),[(.001,0),(.016,0),(.016,.009),(.001,.009)],chrome,32)
 if r['id']=='child':
  # Compact loose stool; retained outside shower and door swing study area.
  sx=9.55;sy=2.89
  box('child_stool_top',(sx-.14,sy-.12,z+.235),(sx+.14,sy+.12,z+.27),wood,.015)
  for dx in [-.10,.10]:
   for dy in [-.08,.08]:curve('stool_leg',[(sx+dx*1.12,sy+dy*1.12,z+.018),(sx+dx,sy+dy,z+.24)],.022,wood)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v27.blend'),compress=True);print('Finished ceramic and basin QA',len(added))
