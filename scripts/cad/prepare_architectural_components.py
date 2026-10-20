"""Explicitly reviewed CAD components and reversible vertical hypotheses for revision 02."""
import json
from pathlib import Path
from shapely.geometry import Polygon,box
from shapely import constrained_delaunay_triangles,set_precision
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'model/production/revision-02'
D=json.loads((ROOT/'model/production/floor_geometry.json').read_text(encoding='utf-8'))
A=json.loads((OUT/'architecture.json').read_text(encoding='utf-8'))
R={r['handle']:r for r in D['curves']}; components=[]
def add(name,f,poly,z,h,handles,kind,confidence='CAD_plan_vertical_working_assumption'):
    poly=set_precision(poly,.00001)
    if poly.geom_type=='MultiPolygon':
        for i,p in enumerate(poly.geoms):add(name+'_'+str(i),f,p,z,h,handles,kind,confidence)
        return
    assert poly.is_valid and poly.area>0
    triangles=list(constrained_delaunay_triangles(poly).geoms)
    assert abs(sum(t.area for t in triangles)-poly.area)<1e-7
    components.append(dict(id=name,floor=f,outline=list(poly.exterior.coords),holes=[list(i.coords) for i in poly.interiors],triangles=[list(t.exterior.coords)[:3] for t in triangles],z=z,height=h,source_handles=handles,kind=kind,status=confidence))
def source(name,handle,z,h,kind):
    r=R[handle];add(name,r['floor'],Polygon([p[:2] for p in r['points']]),z,h,[handle],kind)
# Merge is represented by triangulated manifold prisms in Blender, preserving CAD outlines.
for e in A['walls']:
    p=Polygon(e['outline'],e['holes'])
    add(e['id'],e['floor'],p,0,2.5 if e['floor']=='P0' else 2.0,e['source_handles'],'wall')
for h in ['9FB35684','9FB3568A','9FB3568C','9FB356A1','9FB35964']:
    source('P1_FACADE_POST_'+h,h,0,2,'facade_post')
for h in ['8CD5CB','9FA184C2','9FA184D6','9FA184D9','9FA184E2','9FB356BB']:
    source('DOOR_LEAF_'+h,h,0,2.0,'door_leaf')
for h in ['9FB35095','9FB35130','9FB3558D']:
    source('BASIN_ENVELOPE_'+h,h,.65,.2,'sanitary_envelope')
for h in ['9FB35084','9FB35168','9FB355C7']:
    source('SHOWER_TRAY_'+h,h,0,.06,'sanitary_envelope')
# Wardrobe outlines: crossed MOB diagonals establish these two exact plan rectangles.
for name,hs in [('P0_WARDROBE_BEDROOM',['9FA184A4','9FA184D2','9FA184E0']),('P0_WARDROBE_HALL',['9FA184A3','9FA184D1','9FA184DF'])]:
    pts=[p for h in hs for p in R[h]['points']]
    add(name,'P0',box(min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)),0,2.3,hs,'wardrobe_envelope')
for o in A['openings']:
    (x,y),(xx,yy)=o['points']
    add(o['id'],'P0' if o['floor']=='P0' else 'P1',box(x,y-.025,xx,y+.025),0,2.0,o['source_handles'],'opening_proxy','CAD_symbol_width_verified_vertical_extent_and_type_pending')
# Structural surfaces are separately tagged; no slab thickness or vertical alignment is measured.
add('P0_SLAB','P0',box(1.355190819,-2.338355681,11.12019082,3.571644319),-.2,.2,['9FB34D0D','8CD163','8CD3C5','8CBA3D'],'slab','working_assumption_plan_envelope_and_thickness')
p=box(-10.498000381,-3.583542653,-.787000009,3.57164456).difference(box(-1.937000094,-1.544,-.937000094,2.9))
add('P1_SLAB_WITH_STAIR_VOID','P1',p,-.3,.3,['9FB3552C','9FB35674','9FB35542','9FB35E2C','9FB35E66'],'slab','working_assumption_slab_envelope_void_and_thickness')
add('P1_TERRACE_ENVELOPE','P1',Polygon([(-10.304,-3.784),(-3.927,-3.784),(-3.927,-6.379),(-6.424,-6.379),(-6.424,-9.179),(-10.304,-9.179)]),-.15,.15,['9FB365F2','9FB36579','9FB3657A','9FB36616'],'terrace','working_assumption_open_CAD_contour_not_validated_area')
# Straight treads follow explicit CAD lines, never a generated staircase footprint.
for f,handles in [('P0',['9FB35E58','9FB35E57','9FB35E56','9FB35E55']),('P1',['9FB35E43','9FB35E42','9FB35E41','9FB35E40','9FB35E3F','9FB35E3E','9FB35E3D','9FB35E3C','9FB35E3B','9FB35E3A'])]:
    for i,h in enumerate(handles):
        r=R[h];a,b=r['points'];y=(a[1]+b[1])/2
        add(f+'_TREAD_'+h,f,box(min(a[0],b[0]),y-.266666667,max(a[0],b[0]),y),(.7+i*.175) if f=='P0' else (-2.1+i*.175),.06,[h],'stair_tread','CAD_tread_line_rise_and_depth_provisional_DISCONTINUITY_UNRESOLVED')
# Roofing: two reversible planes, footprint/ridge direction and levels remain hypotheses.
roof=dict(floor='P1',x0=-10.498000381,x1=-.787000009,y0=-3.583542653,y1=3.57164456,eaves=2.0,ridge=3.0,status='working_assumption_F06_ridge_orientation_and_roof_extent_pending')
registration=dict(P0=[0,0,0],P1=[11.907190828,1.245186972,2.8],status='working_assumption_NOT_VALIDATED',basis='X: common right wall and 1m stair width; Y: rear outside WC walls; Z: 2.50m clear + hypothetical 0.30m slab',conflicts=['P0 and P1 stair cut representations do not establish continuous rise or shared landing.','Front facade is offset after rear-wall registration; eaves and roof projection unresolved.','P0 initial winding treads conflict with literal straight-stair intent; retain CAD references.'])
result=dict(components=components,roof=roof,registration=registration,vertical_parameters_m=dict(P0_wall=2.5,P1_wall=2.0,door_leaf=2.0,opening_proxy=2.0,wardrobe=2.3,P1_level=2.8),all_vertical_parameters_status='working_assumption_NOT_EXECUTION_APPROVED')
(OUT/'components.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('components',len(components),'walls',sum(c['kind']=='wall' for c in components))
