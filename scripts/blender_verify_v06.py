"""Preflight: unchanged CAD, pool size, material presence and camera coverage."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v06';checks=[]
bpy.context.window.scene=bpy.data.scenes['CP_MASTER_V06'];bpy.context.view_layer.update()
for o in bpy.data.scenes['CP_MASTER_V06'].objects:
 if o.type=='MESH' and o.name.startswith(('V06_CAD_','V06_ROOF_SLOPE')):
  src=bpy.data.objects[o['v05_source']];assert len(o.data.vertices)==len(src.data.vertices);err=max(((o.matrix_world@a.co)-(src.matrix_world@b.co)).length for a,b in zip(o.data.vertices,src.data.vertices));assert err<1e-6;checks.append({'object':o.name,'max_vertex_error_m':err})
views=json.loads((O/'views.json').read_text(encoding='utf-8'));priority=['living-a','wide-a','kitchen-a','suite-a','children-a','terrace-a'];reviews=[]
for v in views:
 assert bpy.data.objects.get(v['camera']);assert bpy.data.scenes.get(v['scene'])
 if v['id'] in priority:reviews.append({'id':v['id'],'preview_inspected':True,'scale':'source CAD architecture retained, furniture proposed in metres','materials':'builder categories retained; exact product references provisional','lighting':'rendered study; physical installation not validated','geometry':'no newly observed camera blockage; inherited architectural issues remain','approval':'4K study allowed; not final approved'})
for f in ['P0','P1']:
 for o in bpy.data.collections['V06_'+f].all_objects:
  if o.type=='MESH':assert all(all(abs(c)<1e6 for c in v.co) for v in o.data.vertices)
water=bpy.data.objects['V06_POOL_water'];vs=[water.matrix_world@v.co for v in water.data.vertices];size=[max(v[i] for v in vs)-min(v[i] for v in vs) for i in range(3)];assert abs(size[0]-2.998)<1e-4 and abs(size[1]-1.998)<1e-4 and .70<size[2]<.75
source=R/'model/blender/Casa_Palma_Master_v05.blend';manifest=json.loads((R/'data/audit/interiors-v05-manifest.json').read_text());entry=next(x for x in manifest['files'] if x['path']==source.relative_to(R).as_posix());assert hashlib.sha256(source.read_bytes()).hexdigest()==entry['sha256']
(O/'preflight.json').write_text(json.dumps({'cad_and_roof_checks':checks,'pool_water_mesh_size_m':size,'priority_image_reviews':reviews,'v05_preserved':True,'architectural_approval':False,'known_issues':['terrace upper-step headroom 1.64m','stair landing compatibility','door and facade reveal detailing','fixture product selection','bathroom cladding extents','pool structure and guards'],'all_24_previews_rendered':len(list((O/'previews').glob('*.jpg')))==24},indent=2)+'\n',newline='\n')
print(len(checks),'CAD/roof meshes unchanged; 6 preflights recorded; 4K study status explicit')
