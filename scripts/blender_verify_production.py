"""Read production geometry and record numerical checks; no scene mutation."""
import bpy, bmesh, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
d=json.loads((ROOT/'model/production/floor_geometry.json').read_text(encoding='utf-8'))
ref=json.loads((ROOT/'model/cad-reference/reference.json').read_text(encoding='utf-8'))
original=bpy.data.scenes['Scene']
assert len(original.objects)==11
for ob in original.objects:
    rows=[r for r in ref['curves'] if r['layer']==ob.name]
    assert len(rows)==len(ob.data.splines)
    for row,sp in zip(rows,ob.data.splines):
        assert len(row['points'])==len(sp.points)
        assert max(abs(x-y) for p,q in zip(row['points'],sp.points) for x,y in zip(p,q.co[:3]))<1e-5
plan=bpy.data.scenes['CP_PLANTAS_2D'];study=bpy.data.scenes['CP_VOLUME_ESTUDO']
# Evaluate in a scene-specific dependency graph without changing the window's scene.
with bpy.context.temp_override(scene=study,view_layer=study.view_layers[0]):
    graph=bpy.context.evaluated_depsgraph_get()
    solids=[]
    for p in d['footprints']:
        ob=bpy.data.objects[p['id']];evaluated=ob.evaluated_get(graph);mesh=evaluated.to_mesh()
        bm=bmesh.new();bm.from_mesh(mesh)
        actual=abs(bm.calc_volume(signed=True));expected=p['area_m2']*d['preview_heights'][p['floor']]
        assert all(e.is_manifold for e in bm.edges),p['id']
        assert abs(actual-expected)<1e-4,(p['id'],actual,expected)
        solids.append({'id':p['id'],'area_m2':p['area_m2'],'volume_m3':actual,'expected_m3':expected,'manifold':True})
        bm.free();evaluated.to_mesh_clear()
assert len(d['curves'])==621 and len(d['dimensions'])==35
assert all(abs(x['measurement']-x['projected_distance'])<1e-7 for x in d['dimensions'])
report={'file':bpy.data.filepath,'source_scene_unchanged':True,'plan_objects':len(plan.objects),
        'study_objects':len(study.objects),'dimensions_checked':35,'closed_solids':solids,
        'scope':'Footprint and numerical checks only. Heights provisional; not complete architecture.',
        'blender_version':bpy.app.version_string}
(ROOT/'data/audit/production-verification.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
