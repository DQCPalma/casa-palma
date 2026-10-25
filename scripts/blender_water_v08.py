"""Physically separate wavy top from calm underwater interfaces."""
import bpy
o=bpy.data.objects['V08_POOL_water'];top=o.data.materials[0];side=top.copy();side.name='V08_pool_water_interfaces'
p=side.node_tree.nodes.get('Principled BSDF')
for link in list(side.node_tree.links):
 if link.to_socket==p.inputs['Normal']:side.node_tree.links.remove(link)
o.data.materials.append(side)
for f in o.data.polygons:f.use_smooth=False;f.material_index=0 if f.normal.z>.5 else 1
for name in ('V08_POOL_retaining_glass',):
 for f in bpy.data.objects[name].data.polygons:f.use_smooth=False
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];s.world=s.world.copy();s.world.name='V08_terrace_sky';s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.45
o=bpy.data.objects['V08_N0651_P1_styling_176'];a=bpy.data.collections['V08_ARCHIVE_SUPERSEDED']
if o.name not in a.objects:a.objects.link(o)
for c in list(o.users_collection):
 if c!=a:c.objects.unlink(o)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Water interfaces corrected; unsupported prop archived')
