"""Export evaluated geometry, independent preservation checks and passage ray test."""
import bpy,bmesh,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];O=R/'model/interiors-v05';P=json.loads((R/'model/architecture-v04/parameters.json').read_text());reg=P['registration']['P1'];w=next(x for x in P['windows'] if x['id']=='P1_V08')
bpy.context.window.scene=bpy.data.scenes['CP_MASTER_V05'];dg=bpy.context.evaluated_depsgraph_get();dg.update();rows=[];preserved=[];blockers=[];x=(w['x0']+w['x1'])/2+reg[0];y=w['source_symbol_y']+reg[1]
for o in bpy.data.scenes['CP_MASTER_V05'].objects:
 if o.type!='MESH':continue
 if o.name.startswith('V05_GUARD'):
  bm=bmesh.new();bm.from_mesh(o.data);assert bm.calc_volume(signed=True)>0,(o.name,'inverted glass normals');bm.free()
 if o.name.startswith('V05_CAD_') or o.name.startswith('V05_ROOF_'):
  src=bpy.data.objects[o['v04_source']];assert len(src.data.vertices)==len(o.data.vertices)
  err=max(((src.matrix_world@a.co)-(o.matrix_world@b.co)).length for a,b in zip(src.data.vertices,o.data.vertices));assert err<1e-6,(o.name,err);preserved.append({'object':o.name,'max_vertex_error_m':err})
 ev=o.evaluated_get(dg);me=ev.to_mesh();vs=[o.matrix_world@v.co for v in me.vertices]
 if not vs:ev.to_mesh_clear();continue
 if not o.hide_render:
  tree=BVHTree.FromPolygons(vs,[list(p.vertices) for p in me.polygons]);hit=tree.ray_cast(Vector((x,y-.18,reg[2]+1.2)),Vector((0,1,0)),.36)[0]
  if hit is not None:blockers.append(o.name)
 rows.append({'name':o.name,'assembly':o.get('assembly',''),'hidden_render':o.hide_render,'kind':o.get('kind',''),'opening_id':o.get('opening_id',''),'bounds':[[min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)]],'materials':[m.name for m in o.data.materials if m]});ev.to_mesh_clear()
assert not blockers,blockers
panes=[r for r in rows if r['name'].startswith('V05_P1_V08_glass_')];errors=[abs((r['bounds'][0][1]+r['bounds'][1][1])/2-y) for r in panes];assert max(errors)<.011
rails=[r for r in rows if r['name'] in ['V05_P1_V08_rail_0','V05_P1_V08_rail_1']];rails.sort(key=lambda r:r['bounds'][0][2]);clear=rails[1]['bounds'][0][2]-rails[0]['bounds'][1][2];assert abs(clear-1.91)<1e-5
report={'source_meshes_preserved':preserved,'glazing_plane_max_pane_offset_m':max(errors),'measured_clear_height_m':clear,'horizontal_passage_blockers':blockers,'all_access_validated':False,'evaluated_objects':rows}
(O/'geometry-audit.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
bpy.context.window.scene=bpy.data.scenes['CP_V05_CYCLES_PILOT'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Preserved',len(preserved),'architectural meshes; glass plane and 1.91m aperture checked; upper-step conflict remains')
