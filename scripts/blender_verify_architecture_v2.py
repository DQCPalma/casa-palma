"""Refresh generated mesh precision, verify evaluated solids, render technical evidence."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/production/revision-02'
C=json.loads((OUT/'components.json').read_text(encoding='utf-8'))
assert Path(bpy.data.filepath).name=='Casa_Palma_3D_Production_v02.blend'
# Refresh only generated meshes; linked copies share the corrected data.
for e in C['components']:
    o=bpy.data.objects[e['id']];verts=[];idx={};faces=[]
    for tri in e['triangles']:
        face=[]
        for x,y in tri:
            key=(round(x,5),round(y,5))
            if key not in idx:idx[key]=len(verts);verts.append((x,y,e['z']))
            face.append(idx[key])
        a,b,c=[Vector(verts[i]) for i in face]
        if (b-a).cross(c-a).z<0:face.reverse()
        faces.append(face)
    o.data.clear_geometry();o.data.from_pydata(verts,[],faces);o.data.update()
checks=[]
for f in ['P0','P1']:
    bpy.context.window.scene=bpy.data.scenes['CP_R02_'+f];dg=bpy.context.evaluated_depsgraph_get()
    for e in C['components']:
        if e['floor']!=f:continue
        o=bpy.data.objects[e['id']];ev=o.evaluated_get(dg);me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me)
        bad=sum(not ed.is_manifold for ed in bm.edges);volume=bm.calc_volume(signed=False)
        area=0
        for t in e['triangles']:
            a,b,c=t;area+=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2
        expected=area*e['height'];error=abs(volume-expected)
        checks.append(dict(id=e['id'],nonmanifold_edges=bad,volume_m3=volume,expected_volume_m3=expected,error_m3=error))
        bm.free();ev.to_mesh_clear()
        assert bad==0,(e['id'],bad)
        assert error<.0001,(e['id'],volume,expected)
(OUT/'blender-verification.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')
for name,filename in [('CP_R02_P0','P0_axonometry.png'),('CP_R02_P1','P1_axonometry.png'),('CP_R02_DUPLEX_HYPOTHESIS','duplex.png'),('CP_R02_ROOF_HYPOTHESIS','roof-hypothesis.png')]:
    s=bpy.data.scenes[name];s.render.filepath=str(OUT/filename);bpy.ops.render.render(write_still=True,scene=name)
for f in ['P0','P1']:
    s=bpy.data.scenes['CP_R02_'+f];cam=s.camera
    position=cam.location.copy();rotation=cam.rotation_euler.copy();scale=cam.data.ortho_scale
    center=(6.2,.6,0) if f=='P0' else (-5.6,-2.7,0)
    cam.location=(center[0],center[1],30);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=16 if f=='P0' else 21
    s.render.filepath=str(OUT/(f+'_model_top.png'));bpy.ops.render.render(write_still=True,scene=s.name)
    cam.location=position;cam.rotation_euler=rotation;cam.data.ortho_scale=scale
bpy.context.window.scene=bpy.data.scenes['CP_R02_DUPLEX_HYPOTHESIS']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps({'solids_verified':len(checks),'max_volume_error_m3':max(c['error_m3'] for c in checks),'rendered':6}))
