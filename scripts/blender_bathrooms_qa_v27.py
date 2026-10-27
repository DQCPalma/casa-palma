"""QA: remove old partial screens, refine basins, mineral finish and foliage."""
import bpy,bmesh,ast,math,json,random
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v27';added=[];random.seed(27)
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V27_'").replace('wrinkles=.012*','wrinkles=.002*'))
exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds')],type_ignores=[]),'<helpers>','exec'))
archive=bpy.data.collections['V27_REPLACED_BATHROOM_DETAILS']
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
stone=bpy.data.materials['V08_V05_A_Pedra_sinterizada_tipo_Neolith'].copy();stone.name='V27_sintered_stone_visual_sand';stone['status']='sintered stone category retained; sand colour/mineral pattern visual proposal'
nt=stone.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=95;tex.inputs['Detail'].default_value=3
tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],tex.inputs['Vector']);r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.30,.235,.16,1);r.color_ramp.elements[1].color=(.62,.53,.40,1);nt.links.new(tex.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.47
b=nt.nodes.new('ShaderNodeBump');b.inputs['Distance'].default_value=.00018;b.inputs['Strength'].default_value=.18;nt.links.new(tex.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
chrome=bpy.data.materials['V08_A_chrome_fittings'];white=bpy.data.materials['V08_A_sanitary_porcelain'];wood=next(m for m in bpy.data.materials if 'WoodVeneerOak_7760' in m.name)
records=json.loads((O/'verification.json').read_text())
for r in records['rooms']:
 bpy.context.window.scene=bpy.data.scenes['CP_V08_'+r['floor']];bpy.context.view_layer.update();col=bpy.data.collections['V27_WC_'+r['id']]
 x,X,y,Y,z=[r[k] for k in ('x','X','y','Y','z')]
 old=bpy.data.objects.get('V08_D_'+r['id']+'_basin_CAD')
 if old:retire(old)
 # Replace existing countertop by four real stone rims and a sloping recessed basin.
 nm={'master':'V08_N0189_P0_fitting_215','child':'V08_N0170_P0_fitting_192','social':'V08_N0498_P1_fitting_514'}[r['id']];retire(bpy.data.objects[nm])
 cx=(x+X)/2;cy=(y+Y)/2;w=.43;d=.29;Z=z+.85
 box('basin_left',(x,y,z+.78),(cx-w/2,Y,Z),stone,.003);box('basin_right',(cx+w/2,y,z+.78),(X,Y,Z),stone,.003)
 box('basin_back',(cx-w/2,y,z+.78),(cx+w/2,cy-d/2,Z),stone,.003);box('basin_front',(cx-w/2,cy+d/2,z+.78),(cx+w/2,Y,Z),stone,.003)
 vs=[(cx+u*w/2,cy+v*d/2,Z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]+[(cx+u*(w/2-.045),cy+v*(d/2-.045),z+.745) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 basin=mesh('recessed_basin',vs,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],stone)
 for p in basin.data.polygons:p.use_smooth=False
 basin.modifiers.new('Stone thickness','SOLIDIFY').thickness=.012
 lathe('waste',(cx,cy,z+.746),[(.001,0),(.020,0),(.020,.002),(.001,.002)],chrome,48)
 # Existing tap retained; accessories moved up onto new surface.
 for o in list(col.objects):
  if any(k in o.name for k in ['vase','stem','leaf','soap_dispenser','pump','toothbrush']):
   a,b=bounds(o)
   if a[2]<z+1:o.location.z+=.03
 assembly={'master':'shower_206','child':'shower_183','social':'shower_500'}[r['id']]
 for o in list(bpy.context.scene.objects):
  if o.name.startswith('V08_N') and assembly in o.name:
   a,b=bounds(o)
   if b[2]-a[2]>.8 and any('glass' in m.name.lower() for m in o.data.materials if m):retire(o)
   elif .03<b[2]-a[2]<.04 and a[2]>z+.9:retire(o)
   elif a[2]<z+.1:o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(white)
 # Replace diamond leaves by curved lanceolate leaf blades with a central ridge.
 for o in list(col.objects):
  if o.name.startswith('V27_leaf'):
   coords=[v.co.copy() for v in o.data.vertices];a=coords[0];tip=coords[2];axis=tip-a;side=Vector((-axis.y,axis.x,0)).normalized()*.007
   verts=[a,a+axis*.3+side,a+axis*.65+side*.8,tip,a+axis*.65-side*.8,a+axis*.3-side,a+axis*.5+Vector((0,0,.004))]
   old=o.data;me=bpy.data.meshes.new('curved_leaf');me.from_pydata(verts,[],[(i,(i+1)%6,6) for i in range(6)]);me.materials.append(old.materials[0]);o.data=me
 for o in list(bpy.context.scene.objects):
  if o.name in ('V08_D_'+r['id']+'_shower_lining','V08_D_'+('masterWC' if r['id']=='master' else 'childWC')+'_stone_floor'):
   o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(stone)
 # Slim stone splashback inside cabinet width; no room enlargement.
 back=y if r['front']==1 else Y
 box('stone_splashback',(x,back-.008,z+.84),(X,back+.008,z+1.18),stone,.002)
 # Small framed relief on available side wall (not the CAD door opening).
 if r['id']=='child':
  box('art_frame',(9.27,1.339,1.25),(9.65,1.36,1.76),wood,.003)
  box('art_paper',(9.285,1.361,1.265),(9.635,1.365,1.745),white,.001)
  for k in range(5):curve('abstract_relief',[(9.31+k*.05,1.369,1.30),(9.32+k*.05,1.369,1.50),(9.30+k*.05,1.369,1.69)],.002,stone)
 # Tone down original exposure for legible highlights.
 bpy.context.scene.view_settings.exposure=-.7
records['qa']='Old partial shower glazing archived; recessed stone basins; curved leaves; sand tone is provisional, builder sintered stone category retained.'
records['qa_added']=len(added);(O/'verification.json').write_text(json.dumps(records,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v27.blend'),compress=True)
print('QA saved',len(added))
