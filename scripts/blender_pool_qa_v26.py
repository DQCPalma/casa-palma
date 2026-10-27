import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
col=bpy.data.collections['V26_REFERENCE_CHAISE']
assert not col.get('qa_refined')
for o in col.objects:
 if o.name.startswith(('V26_back_shell','V26_back_cushion','V26_back_piping')):o.location.y-=.18
 if o.name.startswith('V26_sage_pillow'):o.location.y+=.035;o.location.z-=.02
 if o.name.startswith('V26_seat'):
  points=o.data.vertices if o.type=='MESH' else [p for s in o.data.splines for p in s.points]
  for p in points:
   if p.co.y < -6.53:p.co.y-=.18*min(1,(-6.53-p.co.y)/.615)
m=bpy.data.materials['V26_sand_chenille'];p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');old=p.inputs['Base Color'].links[0].from_socket;n=m.node_tree.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1;n.inputs[2].default_value=(1,.86,.68,1);m.node_tree.links.new(old,n.inputs[1]);m.node_tree.links.new(n.outputs[0],p.inputs['Base Color'])
col['qa_refined']=True;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
