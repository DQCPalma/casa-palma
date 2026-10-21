"""Program audit and separate review scene, preserving unresolved prior intentions."""
import bpy,json,bmesh
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04'
s=bpy.data.scenes.new('CP_V04_TECHNICAL_REVIEW');s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1400;s.render.resolution_y=1000;s.world=bpy.data.scenes['CP_V04_P0'].world
for f in ['P0','P1']:s.collection.children.link(bpy.data.collections['V04_'+f])
c=bpy.data.collections.new('V04_UNRESOLVED_INTENT');s.collection.children.link(c)
for src in bpy.data.collections['V03_CONFLICTS_REQUIRING_REVIEW'].objects:
    o=src.copy();o.data=src.data.copy();o.name='V04_REVIEW_'+src.name;c.objects.link(o);o['status']='unresolved_child_wardrobe_preserved_not_for_execution'
src=bpy.data.scenes['CP_MASTER_V04'].camera;o=bpy.data.objects.new('V04_REVIEW_CAM',src.data.copy());s.collection.objects.link(o);o.location=src.location.copy();o.rotation_euler=src.rotation_euler.copy();s.camera=o
records=[]
for assembly in sorted(set(o.get('assembly') for o in bpy.data.scenes['CP_MASTER_V04'].objects if o.get('assembly'))):
    obs=[o for o in bpy.data.scenes['CP_MASTER_V04'].objects if o.get('assembly')==assembly];pts=[o.matrix_world@v.co for o in obs for v in o.data.vertices];lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
    records.append({'assembly':assembly,'mesh_count':len(obs),'world_bounds':[lo,hi],'dimensions_m':[hi[i]-lo[i] for i in range(3)],'status':'recovered_placement_not_execution_validated'})
normals=[]
for o in bpy.data.scenes['CP_MASTER_V04'].objects:
    if o.type!='MESH' or not any(k in o.name for k in ['_glass_','_parked_leaf_','_spandrel','_lintel','ROOF_SLOPE']):continue
    bm=bmesh.new();bm.from_mesh(o.data);volume=bm.calc_volume(signed=True);isroof='ROOF_SLOPE'in o.name
    assert isroof or (volume>0 and all(e.is_manifold for e in bm.edges)),o.name
    normals.append({'object':o.name,'signed_volume':volume,'closed_solid':not isroof});bm.free()
(OUT/'program-audit.json').write_text(json.dumps({'assemblies':records,'new_solid_checks':normals,'remaining':{'P0':'Straight stair retained; landing/void mismatch unresolved; hallway 1.11m CAD dimension retained, not full clearance survey; wardrobe conflicts in review; WC equipment remains source study.','P1':'Roof corrected; island body 1.20x0.60m with approximately 0.01m top overhang; office source placement retained; landing and furniture clearances pending.','terrace':'Pool external source envelope 3.20x2.10m; target water/body distinction and structural checks pending. Three 0.26m CAD treads, assumed 0.12m risers. L bench, pergola, lounge and barbecue retained; perimeter guard remains pending.'}},indent=2)+'\n',newline='\n')
bpy.context.window.scene=bpy.data.scenes['CP_V04_P1'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath);print('Program audit and separate review scene saved')
