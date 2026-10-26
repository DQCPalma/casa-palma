import bpy,ast,bmesh,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];col=bpy.data.collections['V21_TERRACE_LOUNGE_KITCHEN'];archive=bpy.data.collections['V21_REPLACED_TERRACE'];added=[]
poolnames={o.name for o in bpy.data.collections['V10_POOL_CLIENT_LAYOUT'].all_objects}
for o in list(s.objects):
 if o.name not in poolnames and any(k in o.name for k in ('P1_lounge','outdoor_sham','rolled_pool_towel')):
  for c in list(o.users_collection):c.objects.unlink(o)
  archive.objects.link(o)
# Fridge carcass hollow, shelves and bottles behind glass rather than intersecting it.
if not col.get('qa_done'):
 src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V21_'");tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box')],type_ignores=[]),'<helpers>','exec'))
 cutter=box('fridge_cutout',(3.27,-3.24,3.29),(4.0,-2.64,3.98),bpy.data.materials['V21_grill_enamel'],0);cutter.hide_render=True;cutter.display_type='WIRE'
 o=bpy.data.objects['V21_counter_carcass'];m=o.modifiers.new('Fridge opening','BOOLEAN');m.operation='DIFFERENCE';m.object=cutter
 bpy.data.objects['V21_fridge_interior'].location.y+=.54
 for o in col.objects:
  if o.name.startswith('V21_bottle'):
   o.location.y+=.22
   if min(v.co.z for v in o.data.vertices)>3.8:o.location.z-=.075
  if o.name.startswith('V21_fridge_shelf'):o.location.y+=.21
 # Warmer outdoor upholstery through a copied Poliigon material; original pool materials untouched.
 m=bpy.data.materials['FabricPlainGreyChenille019_4K'].copy();m.name='V21_outdoor_cream_chenille'
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');socket=p.inputs['Base Color']
 if socket.is_linked:
  old=socket.links[0].from_socket;mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.5;mix.inputs[2].default_value=(.85,.70,.51,1);m.node_tree.links.new(old,mix.inputs[1]);m.node_tree.links.new(mix.outputs[0],socket)
 for o in col.objects:
  if o.name.startswith(('V21_bench_seat','V21_bench_back_pad')):o.data.materials[0]=m
 col['qa_done']=True
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print([(o.name,o.data.energy) for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'])
