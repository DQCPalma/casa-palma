"""Historical baseline and oriented floor data. For full face-pair interpretation run
reconstruct_architecture.py afterwards; closed footprints here are NOT completion.
"""
import hashlib, json, math
from pathlib import Path
import ezdxf
from ezdxf import path as dxfpath
from shapely.geometry import LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, polygonize_full

ROOT = Path(__file__).resolve().parents[2]
ref = json.loads((ROOT/'model/cad-reference/reference.json').read_text(encoding='utf-8'))
doc = ezdxf.readfile(ROOT/ref['source'])
angle = math.radians(-22.8276632962846)
c, s = math.cos(angle), math.sin(angle)
origin = ref['translation_origin']
def rotate(p, absolute=False):
    x,y = p[0],p[1]
    if absolute: x,y=x-origin[0],y-origin[1]
    return [c*x-s*y,s*x+c*y,0.0]
def floor_of(points):
    xs=[p[0] for p in points]
    if max(xs)<0: return 'P1'
    if min(xs)>0: return 'P0'
    raise ValueError('Entity crosses separation gap; manual review required')

curves=[]
for row in ref['curves']:
    pts=[rotate(p) for p in row['points']]
    curves.append(dict(row, points=pts, floor=floor_of(pts)))
dims=[]
for e in doc.modelspace().query('DIMENSION'):
    points=[rotate(e.dxf.defpoint2,True),rotate(e.dxf.defpoint3,True)]
    st=doc.dimstyles.get(e.dxf.dimstyle)
    factor=e.override().dimstyle_attribs.get('dimlfac',st.dxf.get('dimlfac',1))
    labels=[v.text for v in doc.blocks.get(e.dxf.geometry) if v.dxftype()=='MTEXT']
    measure=float(e.get_measurement())
    direction=math.radians(e.dxf.angle)
    delta=e.dxf.defpoint3-e.dxf.defpoint2
    projected=abs(delta.x*math.cos(direction)+delta.y*math.sin(direction))
    assert abs(projected-measure)<1e-7
    assert factor==1
    display_paths=[]
    for v in e.virtual_entities():
        if v.dxftype() in {'LINE','LWPOLYLINE','ARC','CIRCLE'}:
            display_paths.append([rotate(p,True) for p in dxfpath.make_path(v).flattening(.002)])
    dims.append({'handle':e.dxf.handle,'floor':floor_of(points),'points':points,
                 'display_paths':display_paths,
                 'label_position':rotate(e.dxf.text_midpoint,True),'labels':labels,
                 'measurement':measure,'projected_distance':projected,'dimlfac':factor})
# Nominal references already documented by client/PDF; do not fit or deform CAD to rounding.
calibration=[]
for handle,nominal,source in [('9FA4448F',1.11,'project.json F07 / corridor'),
                             ('9FA444D1',2.81,'technical PDF / dimension 2.81'),
                             ('9FB35B47',1.77,'technical PDF / dimension 1.77')]:
    dim=next(d for d in dims if d['handle']==handle)
    calibration.append({'handle':handle,'nominal_m':nominal,'raw':dim['measurement'],
                        'ratio_m_per_unit':nominal/dim['measurement'],'reference':source})
assert all(abs(x['ratio_m_per_unit']-1)<1e-4 for x in calibration)

footprints=[]; unresolved={}; rejected=[]
for floor in ['P0','P1']:
    rows=[r for r in curves if r['floor']==floor and r['layer']=='_PAREDES']
    lines=[LineString([(round(x,5),round(y,5)) for x,y,z in r['points']]) for r in rows]
    polys,cuts,dangles,invalid=polygonize_full(unary_union(lines))
    unresolved[floor]={'cuts':len(cuts.geoms),'dangles':len(dangles.geoms),
                       'invalid':len(invalid.geoms),'dangle_lines':[list(g.coords) for g in dangles.geoms]}
    for i,p in enumerate(polys.geoms):
        identifier=f'{floor}_WALL_{i:02}'
        reason='common circulation outside apartment' if floor=='P0' and p.bounds[3]<-3.48 else 'CAD sliver' if p.area<0.001 else None
        if reason:
            rejected.append({'id':identifier,'area':p.area,'reason':reason});continue
        p=orient(p,sign=1)
        assert p.is_valid and not p.interiors
        handles=[r['handle'] for r,l in zip(rows,lines) if p.boundary.intersection(l).length>1e-5]
        footprints.append({'id':identifier,'floor':floor,'area_m2':p.area,'outline':list(p.exterior.coords),
                           'source_handles':handles,'status':'closed_CAD_wall_footprint_height_unvalidated'})

result={'schema':1,'source':ref['source'],'source_sha256':ref['sha256'],
        'units':'meters','scale_m_per_drawing_unit':1.0,
        'scale_status':'calibrated_against_documented_nominal_dimensions_not_as_built_certification',
        'rotation_degrees':math.degrees(angle),'source_origin':origin,'calibration':calibration,
        'floor_rule':'rotated X < 0: P1 (Sala/Cozinha); X > 0: P0 (Suites/Hall); no crossing entities',
        'polygon_rounding_m':0.00001,'curves':curves,'dimensions':dims,'footprints':footprints,
        'unresolved':unresolved,'rejected':rejected,
        'preview_heights':{'P0':2.5,'P1':2.0},
        'height_status':'working_assumption F05/F06; P1 lower envelope only, not final roof',
        'floor_elevation_status':'unknown; floors presented side by side, not vertically aligned'}
out=ROOT/'model/production';out.mkdir(exist_ok=True)
(out/'floor_geometry.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'curves':len(curves),'dimensions':len(dims),'footprints':len(footprints),
                  'per_floor':{f:sum(r['floor']==f for r in curves) for f in ['P0','P1']},
                  'unresolved':{f:{k:v for k,v in r.items() if k!='dangle_lines'} for f,r in unresolved.items()},
                  'calibration':calibration},ensure_ascii=False))

