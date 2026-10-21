"""Geometric checks on evaluated Blender meshes, including explicit known failures."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04';P=json.loads((OUT/'parameters.json').read_text(encoding='utf-8'));reg=P['registration']['P1'];R=P['roof']
assert hashlib.sha256((ROOT/'model/blender/Casa_Palma_Master_v03.blend').read_bytes()).hexdigest()==P['preserved_v03_sha256']
bpy.context.window.scene=bpy.data.scenes['CP_MASTER_V04'];dg=bpy.context.evaluated_depsgraph_get();dg.update()
def verts(o):return [o.matrix_world@v.co for v in o.data.vertices]
roofs=[bpy.data.objects['V04_ROOF_SLOPE_'+str(i)] for i in range(2)];rv=[p for o in roofs for p in verts(o)];peak=max(p.z for p in rv);ridge=[p for p in rv if abs(p.z-peak)<1e-5]
assert max(p.y for p in ridge)-min(p.y for p in ridge)<1e-5
assert abs(peak-reg[2]-3)<1e-5 and abs(min(p.z for p in rv)-reg[2]-2)<1e-5
trees=[];footprints=[];projections=[]
for o in bpy.data.scenes['CP_MASTER_V04'].objects:
    if o.type!='MESH':continue
    if o.get('kind') in ['wall','facade_post'] or o.name.endswith(('_spandrel','_lintel')):
        ev=o.evaluated_get(dg);me=ev.to_mesh();vs=[o.matrix_world@v.co for v in me.vertices];trees.append((o.name,BVHTree.FromPolygons(vs,[list(p.vertices) for p in me.polygons])));ev.to_mesh_clear()
    if o.name.startswith('V04_CAD_'):
        src=bpy.data.objects[o['v03_source']];a=verts(o);b=verts(src)
        for i in [0,1]:
            assert abs(min(v[i] for v in a)-min(v[i] for v in b))<1e-5 and abs(max(v[i] for v in a)-max(v[i] for v in b))<1e-5,(o.name,i)
        footprints.append({'object':o.name,'xy_bounds_preserved':True})
        projections.append({'object':o.name,'source_faces':[[[src.data.vertices[i].co.x,src.data.vertices[i].co.y] for i in p.vertices] for p in src.data.polygons],'current_faces':[[[o.data.vertices[i].co.x,o.data.vertices[i].co.y] for i in p.vertices] for p in o.data.polygons]})
checks=[]
for w in P['windows']:
    dx,dy,dz=P['registration'][w['floor']];x=(w['x0']+w['x1'])/2+dx;y=w['y']+dy;z=(w['sill']+w['head'])/2+dz
    hits=[]
    for name,tree in trees:
        loc,normal,idx,dist=tree.ray_cast(Vector((x,y-.18,z)),Vector((0,1,0)),.36)
        if loc is not None:hits.append(name)
    glazing=[o for o in bpy.data.objects if o.name.startswith('V04_'+w['id']+'_glass_')]
    offsets=[abs(sum(p.y for p in verts(o))/len(o.data.vertices)-y) for o in glazing]
    assert max(offsets)<.011,(w['id'],offsets)
    checks.append({'id':w['id'],'opening_ray_blockers':hits,'wall_opening_clear':not hits,'glass_max_plane_offset_m':max(offsets)})
    assert not hits,(w['id'],hits)
w=next(w for w in P['windows'] if w['id']=='P1_V08');clear_h=w['head']-w['sill']-.09;clear_w=w['width']/2
# Test the central horizontal aperture against all structural and glazing meshes.
x=(w['x0']+w['x1'])/2+reg[0];y=w['y']+reg[1];z=reg[2]+1.2;barriers=[]
for o in bpy.data.scenes['CP_MASTER_V04'].objects:
    if o.type!='MESH' or o.name.startswith('V04_ROOF'):continue
    ev=o.evaluated_get(dg);me=ev.to_mesh();tree=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[list(p.vertices) for p in me.polygons]);hit=tree.ray_cast(Vector((x,y-.18,z)),Vector((0,1,0)),.36)[0];ev.to_mesh_clear()
    if hit is not None:barriers.append(o.name)
assert not barriers,barriers
report={'roof_ridge_parallel_to_facades':True,'eaves_above_living_floor_m':min(p.z for p in rv)-reg[2],'ridge_above_living_floor_m':peak-reg[2],'CAD_xy_bounds':footprints,'openings':checks,'terrace_horizontal_aperture_clear':True,'terrace_clear_width_m':clear_w,'terrace_clear_height_m':clear_h,'terrace_adequate_headroom':False,'architectural_validation_complete':False,'known_failures':['Terrace door clear height only %.2fm: +0.36m terrace vs 2.00m eaves; needs measured section. This must not be presented as a functional validated access.'%clear_h,'Stair connection/landing still provisional.'],'roof_vertices':[[list(p) for p in verts(o)] for o in roofs]}
(OUT/'footprint-projections.json').write_text(json.dumps(projections)+'\n',newline='\n')
(OUT/'geometric-verification.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n');print(json.dumps({k:v for k,v in report.items() if k not in ['CAD_xy_bounds','openings','roof_vertices']}))
