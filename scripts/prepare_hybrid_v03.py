"""Rigid, per-assembly registration of web furnishings against preserved CAD walls."""
import json,math
from pathlib import Path
from collections import defaultdict,Counter
from shapely.geometry import box,Polygon
from shapely.ops import unary_union
from shapely.affinity import translate,scale
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/hybrid-v03';OUT.mkdir(exist_ok=True)
W=json.loads((ROOT/'model/web-v16/scene.json').read_text(encoding='utf-8'))
A=json.loads((ROOT/'model/production/revision-02/architecture.json').read_text(encoding='utf-8'))
C=json.loads((ROOT/'model/production/revision-02/components.json').read_text(encoding='utf-8'))
base={0:[10.97019082,3.311644319,0],1:[-.817000009,2.771457347,-2.8]}
walls={f:unary_union([Polygon(e['outline'],e['holes']) for e in A['walls'] if e['floor']=='P'+str(f)]) for f in [0,1]}
foot={f:Polygon(next(e for e in C['components'] if e['floor']=='P'+str(f) and e['kind']=='slab')['outline']) for f in [0,1]}
terrace=Polygon(next(e for e in C['components'] if e['kind']=='terrace')['outline'])
groups=defaultdict(list);excluded=[]
def semantic(n):
    cs=n['userData'].get('migration',{}).get('contexts',[]);lines=n['userData'].get('migration',{}).get('sourceLines',[]);ln=lines[-1] if lines else 0;f=n['floor']
    names=[c['name'] for c in cs]
    if f not in [0,1]:return None,'roof_or_environment_preserved_in_reference',ln
    if 'wall' in names:return None,'CAD_walls_take_precedence',ln
    if 'windowPanel' in names:return None,'CAD_openings_take_precedence',ln
    if ln in [41,89,90,103,105,107,142,143,145,172]:return None,'architecture_or_skirting_replaced_by_CAD',ln
    if ln in [52,55,135] and names==['box']:return None,'wet_floor_surface_not_duplicated',ln
    if f==0 and ln not in [47,49,50,52,53,54,55,56,57,63,66,70,71,78,81,82,86,87,174]:return None,'unclassified_preserved_in_reference',ln
    if f==1 and not (109<=ln<=168 or ln in [175,176,177]):return None,'unclassified_preserved_in_reference',ln
    for ctx in cs:
        if ctx['name'] in ['fitting','bed','shower','plant','artwork','lamp','corridorWardrobe','masterWardrobe','chair','rug','curtain']:
            return ctx['name']+'_'+str(ctx['id']),ctx['name'],ln
    if f==0:
        tag='stair' if ln in [63,66] else 'kids_wardrobe' if ln in [70,71] else 'under_stair_storage' if ln==78 else 'hall_return' if ln in [81,82] else 'crib' if ln==50 else 'entry' if ln==86 else 'lighting'
    else:
        tag='sofa' if 110<=ln<=116 else 'coffee_table' if ln==117 else 'TV' if ln==118 else 'dining_table' if ln==121 else 'office' if 125<=ln<=128 else 'kitchen_base' if ln==131 else 'kitchen_tall' if ln==132 else 'kitchen_tap' if ln==133 else 'island' if ln==134 else 'breakfast' if 137<=ln<=139 else 'terrace_steps' if ln==144 else 'terrace_bench' if 146<=ln<=149 else 'pool' if 152<=ln<=153 else 'terrace_table' if ln==150 else 'lounge' if 155<=ln<=159 else 'pergola' if 162<=ln<=163 else 'barbecue' if ln==164 else 'styling_'+str(ln)
    return tag,tag,ln
for n in W['nodes']:
    if not n.get('geometry'):continue
    key,kind,ln=semantic(n)
    if key is None:excluded.append(dict(id=n['id'],reason=kind));continue
    f=n['floor'];lo,hi=n['worldBounds'];tx,ty,tz=base[f]
    rect=box(tx-hi[2],ty-hi[0],tx-lo[2],ty-lo[0])
    groups[(f,key)].append(dict(id=n['id'],kind=kind,line=ln,bounds=list(rect.bounds),zmin=lo[1]+tz,zmax=hi[1]+tz))
placements=[]
for (f,key),items in groups.items():
    p=unary_union([box(*i['bounds']) for i in items]);kind=items[0]['kind'];ln=items[0]['line']
    outside=f==1 and (142<=ln<=165 or min(i['bounds'][1] for i in items)<-3.8)
    dx,dy=( -.14,-.36) if outside else (0,0)
    sx,sy=1,1;scale_origin=list(p.centroid.coords)[0];adaptation=None
    if f==0 and kind=='bed' and ln==49:dx,dy=1.7,-1.9
    if kind=='masterWardrobe':
        target=Polygon(next(e for e in C['components'] if e['id']=='P0_WARDROBE_BEDROOM')['outline'])
        x0,y0,x1,y1=p.bounds;u0,v0,u1,v1=target.bounds
        sx,sy=(u1-u0)/(x1-x0),(v1-v0)/(y1-y0)
        p=scale(p,xfact=sx,yfact=sy,origin=scale_origin)
        dx,dy=target.centroid.x-p.centroid.x,target.centroid.y-p.centroid.y
        adaptation='Individual built-in wardrobe XY resized to CAD crossed-diagonal footprint; no global fit'
    if kind=='terrace_bench':
        sy=.92;p=scale(p,yfact=sy,origin=scale_origin);dy=-.27
        adaptation='Individual L bench depth compressed 8% to fit interpreted terrace arm; provisional'
    if kind=='terrace_steps':dy=0
    if kind=='pool':dy=-.28
    allowed=terrace if outside else foot[f]
    def score(x,y):
        q=translate(p,xoff=x,yoff=y)
        return q.intersection(walls[f]).area+q.difference(allowed.buffer(.015)).area
    before=score(dx,dy)
    # Preserve assembly geometry and scale; never move pieces independently.
    if before>.002 and kind not in ['stair','under_stair_storage','hall_return','lighting','curtain','artwork','terrace_steps']:
        candidates=[(score(dx+x*.05,dy+y*.05),math.hypot(x,y),dx+x*.05,dy+y*.05) for x in range(-8,9) for y in range(-8,9)]
        best=min(candidates,key=lambda a:(a[0]>.002,a[1] if a[0]<=.002 else a[0]))
        if best[0]<before:dx,dy=best[2],best[3]
    after=score(dx,dy)
    status='provisional_rigid_placement' if after<.002 else 'conflict_requires_review'
    # Stair conflicts are vertical/topological even if its plan fits.
    if kind in ['stair','under_stair_storage','hall_return']:status='provisional_stair_and_revision_compatibility_pending'
    if kind in ['artwork','terrace_steps']:status='provisional_wall_mount_or_threshold_pending'
    placements.append(dict(assembly='P'+str(f)+'_'+key,floor=f,kind=kind,source_ids=[i['id'] for i in items],source_lines=sorted(set(i['line'] for i in items)),base_translation=base[f],local_adjustment=[dx,dy,0],plan_conflict_area_before_m2=before,plan_conflict_area_after_m2=after,status=status,scale=[sx,sy,1],scale_origin=list(scale_origin),adaptation=adaptation))
result=dict(source_sha256=W['source_sha256'],coordinate_rule='CAD local X = originX - Three Z; CAD local Y = originY - Three X; CAD local Z = Three Y - floor level. Proper rigid rotation after Y-up conversion.',placements=placements,excluded=excluded,cad_registration=C['registration'],limitations=['Bounding-envelope wall/outer-contour screen only, not clearance or accessibility validation.','No global scale fit; sizes retained except explicitly recorded built-in wardrobe and L-bench adaptations.','Stair preserved as web hypothesis; landing and CAD void unresolved.','All interior placements remain provisional; CAD walls unchanged.'])
(OUT/'placement.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print('selected',sum(len(p['source_ids']) for p in placements),'assemblies',len(placements),'excluded',len(excluded));print(Counter(p['status'] for p in placements))
for p in placements:
    if p['status']=='conflict_requires_review':print(p['assembly'],round(p['plan_conflict_area_after_m2'],3))
