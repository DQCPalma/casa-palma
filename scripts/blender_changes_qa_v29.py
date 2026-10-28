import bpy,bmesh,ast,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];added=[]
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V29_'") );exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box','bounds')],type_ignores=[]),'<helpers>','exec'))
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update();archive=bpy.data.collections['V29_REPLACED']
def retire(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 archive.objects.link(o)
for o in list(bpy.data.collections['V18_CHILDREN_REFERENCE'].objects):
 if o.name.startswith(('V18_knitted_puff','V18_puff_knit','V18_puff_top')):o.location.x+=1.65;o.location.y+=.15
 if o.name.startswith(('V18_picture_frame_left','V18_picture_paper_left','V18_picture_stem','V18_picture_leaf')):
  a,b=bounds(o)
  if b[0]<5.3:retire(o)
 if o.name.startswith(('V18_book_ledge','V18_shelf_book','V18_left_shelf','V18_shelf_rabbit','V18_shelf_plant','V18_bedside','V18_mushroom')):o.location.y+=.07
col=bpy.data.collections['V29_CHILDREN_BUNK'];wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K']
for o in list(col.objects):
 if 'diamond_lattice' in o.name:retire(o)
# Perforated solid joinery, small diamond holes as in reference (not woven rattan).
for base in (.165,1.335):
 vs=[];fs=[];ny=32;nz=5;dy=2.0/ny;dz=.315/nz
 for j in range(ny):
  for k in range(nz):
   y=.46+j*dy;z=base+k*dz;cy=y+dy/2;cz=z+dz/2;off=len(vs)
   ring=[(y,z),(y+dy,z),(y+dy,z+dz),(y,z+dz),(cy,cz-.013),(cy+.008,cz),(cy,cz+.013),(cy-.008,cz)]
   vs.extend([(6.215,a,b) for a,b in ring]);fs.extend([(off+i,off+(i+1)%4,off+4+(i+1)%4,off+4+i) for i in range(4)])
 o=mesh('perforated_guard',vs,fs,wood)
 for p in o.data.polygons:p.use_smooth=False
 o.modifiers.new('Panel thickness','SOLIDIFY').thickness=.018
 uv=o.data.uv_layers.new(name='MetricUV')
 for p in o.data.polygons:
  for li in p.loop_indices:
   v=o.data.vertices[o.data.loops[li].vertex_index].co;uv.data[li].uv=(v.y/1.4,v.z/1.4)
for o in col.objects:
 if 'globe' in o.name and o.type=='MESH':
  p=o.data.materials[0].copy();p.name='V29_reading_globe';bs=next(n for n in p.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Emission Color'].default_value=(1,.72,.4,1);bs.inputs['Emission Strength'].default_value=2;o.data.materials[0]=p
  a,b=bounds(o);d=bpy.data.lights.new(o.name+'_light','POINT');d.energy=3;d.color=(1,.78,.55);d.shadow_soft_size=.06;light=bpy.data.objects.new(d.name,d);col.objects.link(light);light.location=((a[0]+b[0])/2+.07,(a[1]+b[1])/2,(a[2]+b[2])/2)
for o in bpy.data.collections['V29_KITCHEN_TOP_STORAGE'].objects:
 if o.type=='MESH':
  for p in o.data.polygons:p.use_smooth=False
  be=o.modifiers.new('Joinery edge','BEVEL');be.width=.0015;be.segments=3
# Full bunk camera, no wall hidden.
d=bpy.data.cameras.new('V29_CAM_bunk');cam=bpy.data.objects.new(d.name,d);bpy.context.scene.collection.objects.link(cam);cam.location=(7.95,1.15,1.30);cam.rotation_euler=(Vector((5.70,1.15,1.23))-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=15
p=R/'model/visual-v29/views.json';views=json.loads(p.read_text(encoding='utf-8-sig'));views[0]={'id':'bunk','room':'Beliche','floor':'P0','scene':'CP_V08_P0','camera':cam.name};p.write_text(json.dumps(views,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v29.blend'),compress=True)

