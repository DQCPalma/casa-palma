"""Verify live master against immutable source scenes and export inspection bounds."""
import bpy,json,math
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/hybrid-v03'
P=json.loads((OUT/'placement.json').read_text());C=json.loads((ROOT/'model/production/revision-02/components.json').read_text())
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v03.blend'
source={o.get('three_id'):o for o in bpy.data.objects if o.name.startswith('WEB_') and o.get('three_id')}
allobjs={o.get('three_id'):o for o in bpy.data.objects if o.name.startswith('V03_N')}
checks=[];bounds=[]
for p in P['placements']:
    sc=Vector((*p['scale_origin'],0));S=Matrix.Diagonal((*p['scale'],1));f='P'+str(p['floor'])
    T=Matrix.Translation(Vector(C['registration'][f]))@Matrix.Translation(Vector(p['local_adjustment']))@Matrix.Translation(sc)@S@Matrix.Translation(-sc)@Matrix.Translation(Vector(p['base_translation']))@Matrix.Rotation(-math.pi/2,4,'Z')
    for sid in p['source_ids']:
        o=allobjs[sid];src=source[sid];expected=T@src.matrix_world
        err=max(abs(o.matrix_world[i][j]-expected[i][j]) for i in range(4) for j in range(4));assert err<1e-5,(sid,err)
        ve=max((v.co-w.co).length for v,w in zip(o.data.vertices,src.data.vertices));assert ve==0
        assert len(o.data.polygons)==len(src.data.polygons)
        assert [m.name for m in o.data.materials]==[m.name for m in src.data.materials]
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        bounds.append({'id':sid,'assembly':p['assembly'],'floor':p['floor'],'kind':p['kind'],'status':p['status'],'bounds':[[fn(v[i] for v in pts) for i in range(3)] for fn in [min,max]]})
        checks.append({'id':sid,'matrix_error':err,'vertex_error':ve})
cad=[]
for o in bpy.data.objects:
    if not o.name.startswith('V03_CAD_'):continue
    src=bpy.data.objects[o['cad_component_id']];assert len(o.data.vertices)==len(src.data.vertices)
    err=max((v.co-w.co).length for v,w in zip(o.data.vertices,src.data.vertices));assert err==0
    assert [(m.type,m.thickness,m.offset) for m in o.modifiers]==[(m.type,m.thickness,m.offset) for m in src.modifiers]
    cad.append({'id':o['cad_component_id'],'vertex_error':err})
(OUT/'bounds.json').write_text(json.dumps(bounds,indent=2)+'\n',newline='\n')
(OUT/'independent-verification.json').write_text(json.dumps({'mesh_checks':checks,'cad_checks':cad,'passed':True,'note':'Verifies migration/transforms/material preservation, not architectural feasibility.'},indent=2)+'\n',newline='\n')
print(json.dumps({'passed':True,'web_meshes':len(checks),'CAD_components':len(cad),'max_matrix_error':max(e['matrix_error'] for e in checks)}))
