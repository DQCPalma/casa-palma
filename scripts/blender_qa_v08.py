"""Roof junction repair and pool presentation QA; no architecture hidden for rendering."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v08'
y0=-2.03835578;y1=3.81564301882;ym=(y0+y1)/2
def roof(y):return 5.8-abs(y-ym)/((y1-y0)/2)
fixed=[]
for o in bpy.data.collections['V08_P1'].all_objects:
 if o.type!='MESH' or o.get('kind') not in ('wall','facade_post'):continue
 bm=bmesh.new();bm.from_mesh(o.data);inv=o.matrix_world.inverted()
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=inv@Vector((0,ym,0)),plane_no=(o.matrix_world.to_3x3().transposed()@Vector((0,1,0))).normalized(),clear_inner=False,clear_outer=False)
 for v in bm.verts:
  p=o.matrix_world@v.co
  if p.z>4.4:p.z=roof(p.y);v.co=inv@p
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();fixed.append(o.name)
# Separate material-only pool water refinement, physically lit with real geometry.
m=bpy.data.materials['V08_pool_water_clear'];nt=m.node_tree
for n in nt.nodes:
 if n.type=='BUMP':n.inputs['Distance'].default_value=.004;n.inputs['Strength'].default_value=.13
 if n.type=='VOLUME_ABSORPTION':n.inputs['Density'].default_value=.08
o=bpy.data.objects['V08_CAM_pool-detail'];o.location=(2.55,-3.9,4.65);o.rotation_euler=(Vector((3.45,-6.15,3.85))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=24
s=bpy.data.scenes['CP_V08_TERRACE_DUSK'];d=bpy.data.lights.new('V08_pool_sun','SUN');d.energy=2.2;d.angle=math.radians(5);d.color=(1,.81,.62);light=bpy.data.objects.new(d.name,d);s.collection.objects.link(light);light.rotation_euler=(.55,-.4,-.6)
for name in ('V08_POOL_water','V08_POOL_retaining_glass'):
 o=bpy.data.objects[name]
 if hasattr(o.cycles,'is_caustics_caster'):o.cycles.is_caustics_caster=True
for o in bpy.data.collections['V08_P1'].all_objects:
 if o.name.startswith('V08_POOL') and hasattr(o.cycles,'is_caustics_receiver'):o.cycles.is_caustics_receiver=True
if hasattr(d.cycles,'is_caustics_light'):d.cycles.is_caustics_light=True
views=json.loads((O/'views.json').read_text());v=next(x for x in views if x['id']=='pool-detail');v.update(position=list(bpy.data.objects['V08_CAM_pool-detail'].location),target=[3.45,-6.15,3.85],lens=24);(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'qa-junctions.json').write_text(json.dumps(dict(walls_split_at_ridge=fixed,eaves_m=[roof(y0)-2.8,roof(y1)-2.8],ridge_m=3,roof_ridge_status='working_assumption',pool_nominal_dimensions=[3,2,.72]),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Wall roof junctions split and fitted:',len(fixed))
