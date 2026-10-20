"""Auditable face-pair reconstruction. Does not extend lines or close longitudinal gaps."""
import json, math
from pathlib import Path
from collections import Counter
import ezdxf
from ezdxf import disassemble, path as dxfpath
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'model/production/revision-02'; OUT.mkdir(exist_ok=True)
D=json.loads((ROOT/'model/production/floor_geometry.json').read_text(encoding='utf-8'))
doc=ezdxf.readfile(ROOT/D['source'])
rows=list(D['curves'])
angle=math.radians(D['rotation_degrees']);cs,sn=math.cos(angle),math.sin(angle)
def rotate(p):
    x,y=p[0]-D['source_origin'][0],p[1]-D['source_origin'][1]
    return [cs*x-sn*y,sn*x+cs*y,0]
for insert in doc.modelspace().query('INSERT'):
    if insert.dxf.layer!='VÃOS': continue
    for index,v in enumerate(disassemble.recursive_decompose([insert])):
        if v.dxftype() not in ['LINE','LWPOLYLINE','ARC']: continue
        ps=[rotate(p) for p in dxfpath.make_path(v).flattening(.002)]
        rows.append(dict(handle=insert.dxf.handle+':'+str(index),parent_insert=insert.dxf.handle,block=insert.dxf.name,layer='VÃOS',floor='P0' if min(p[0] for p in ps)>0 else 'P1',points=ps))
byhandle={r['handle']:r for r in rows}
def line(r): return LineString([p[:2] for p in r['points']])
def parts(g): return list(g.geoms) if hasattr(g,'geoms') else [g]
def record(p,f,handles,method):
    return dict(floor=f,outline=list(p.exterior.coords),holes=[list(r.coords) for r in p.interiors],area_m2=p.area,source_handles=sorted(set(handles)),method=method)

elements=[]; reports={}; residual=[]; openings=[]
for f in ['P0','P1']:
    # Common staircase below the private entrance is deliberately outside this scope.
    roi=box(-20,-2.33835568,20,10) if f=='P0' else box(-20,-20,20,20)
    wallrows=[r for r in rows if r['floor']==f and r['layer']=='_PAREDES']
    seg=[]
    for r in wallrows:
        for j,(a,b) in enumerate(zip(r['points'],r['points'][1:])):
            dx,dy=b[0]-a[0],b[1]-a[1]; length=math.hypot(dx,dy)
            if length<.005: continue
            if min(abs(dx),abs(dy))>.002: continue
            axis=0 if abs(dx)>abs(dy) else 1; other=1-axis
            seg.append(dict(handle=r['handle'],axis=axis,q=(a[other]+b[other])/2,lo=min(a[axis],b[axis]),hi=max(a[axis],b[axis]),index=j))
    candidates=[]
    for i,a in enumerate(seg):
        for b in seg[i+1:]:
            if a['axis']!=b['axis']: continue
            thickness=abs(a['q']-b['q']);lo=max(a['lo'],b['lo']);hi=min(a['hi'],b['hi'])
            if not (.065<=thickness<=.36 and hi-lo>=.045): continue
            # Split at every intervening face; accept only nearest opposing faces locally.
            blockers=[s for s in seg if s['axis']==a['axis'] and min(a['q'],b['q'])+.003<s['q']<max(a['q'],b['q'])-.003]
            intervals=[(lo,hi)]
            for s in blockers:
                remaining=[]
                for l,h in intervals:
                    if s['hi']<=l or s['lo']>=h: remaining.append((l,h))
                    else:
                        if s['lo']>l: remaining.append((l,s['lo']))
                        if s['hi']<h: remaining.append((s['hi'],h))
                intervals=remaining
            for l,h in intervals:
                if h-l<.045: continue
                p=box(l,min(a['q'],b['q']),h,max(a['q'],b['q'])) if a['axis']==0 else box(min(a['q'],b['q']),l,max(a['q'],b['q']),h)
                p=p.intersection(roi)
                if p.area>.0005: candidates.append((p,[a['handle'],b['handle']],'opposing_faces_no_longitudinal_extension'))
    for old in D['footprints']:
        if old['floor']==f: candidates.append((Polygon(old['outline']),old['source_handles'],'closed_CAD_footprint'))
    # Reviewed L/T junctions. Bounds come ONLY from referenced CAD vertices.
    joins={'P0':[
        (['9FB34D0D','8CD7C3','8CD165'],[1.35519081948,-2.3383556815,1.62519081948,-2.188367905]),
        (['9FB34D0D','9FA1847A','9FA1847B'],[1.35519081948,-.618367917,1.62519081948,-.468367917]),
        (['9FA1847A','9FA1847B','9FA1847C','9FA184D3'],[3.915193782,-.618368967,4.045190833,-.468368934])],
        'P1':[
        (['9FB3552C','9FB3552D','9FB35674','9FB355C8'],[-10.498000381,-3.583542653,-10.198000009,-3.28354291]),
        (['9FB3552C','9FB355C9','9FB355D8'],[-10.4980036,-1.893543167,-10.198000009,-1.743543167]),
        (['9FB355CA','9FB355CB','9FB35674','9FB355C8'],[-7.907000188,-3.583542653,-7.757000009,-3.283542653])]}
    for hs,bounds in joins[f]: candidates.append((box(*bounds),hs,'reviewed_L_T_junction_CAD_vertex_bounds'))
    merged=unary_union([p for p,_,_ in candidates])
    for p in parts(merged):
        if p.geom_type!='Polygon': continue
        handles=[h for q,hs,_ in candidates if q.intersection(p).area>.000001 for h in hs]
        rec=record(p,f,handles,'union_closed_and_nearest_parallel_faces')
        rec['id']=f+'_W'+str(sum(e['floor']==f for e in elements)+1).zfill(2)
        rec['evidence_pairs']=[dict(handles=hs,outline=list(q.exterior.coords),method=m) for q,hs,m in candidates if q.intersection(p).area>.000001]
        elements.append(rec)
    source=unary_union([line(r).intersection(roi) for r in wallrows])
    # Coverage measures source wall line length lying on/inside reconstructed material.
    covered=source.intersection(merged.buffer(.003)).length
    oldunion=unary_union([Polygon(p['outline']) for p in D['footprints'] if p['floor']==f])
    rem=source.difference(merged.buffer(.003))
    for j,g in enumerate(parts(rem)):
        if g.geom_type=='LineString' and g.length>.01:
            residual.append(dict(id=f+'_R'+str(j).zfill(2),floor=f,points=list(g.coords),length_m=g.length,source_handles=[r['handle'] for r in wallrows if line(r).distance(g)<.004]))
    reports[f]=dict(source_wall_length_m=source.length,covered_length_m=covered,coverage_ratio=covered/source.length,previous_coverage_ratio=source.intersection(oldunion.buffer(.003)).length/source.length,footprint_area_m2=merged.area,previous_area_m2=oldunion.area,candidate_pairs=len(candidates),outside_scope_length_m=sum(line(r).difference(roi).length for r in wallrows))
    # Opening symbols: nearest pairs in dedicated VAO layers, not wall gap closing.
    vr=[r for r in rows if r['floor']==f and r['layer'] in ['VÃOS','VAO'] and len(r['points'])==2]
    for i,a in enumerate(vr):
        pa,pb=a['points'];dx=pb[0]-pa[0];dy=pb[1]-pa[1]
        if abs(dy)>.002 or abs(dx)<.5: continue
        for b in vr[i+1:]:
            qa,qb=b['points']
            if abs(qa[1]-qb[1])>.002 or not .035<abs(pa[1]-qa[1])<.065: continue
            lo=max(min(pa[0],pb[0]),min(qa[0],qb[0]));hi=min(max(pa[0],pb[0]),max(qa[0],qb[0]))
            if hi-lo<.5: continue
            y=(pa[1]+qa[1])/2
            if not roi.covers(LineString([(lo,y),(hi,y)])): continue
            openings.append(dict(id=f+'_V'+str(len(openings)+1).zfill(2),floor=f,kind='paired_opening_symbol_type_and_vertical_extent_pending',points=[[lo,y],[hi,y]],width_m=hi-lo,source_handles=[a['handle'],b['handle']],wall_collision_m=merged.intersection(LineString([(lo,y),(hi,y)])).length))

audit=dict(modelspace_types=dict(Counter(e.dxftype() for e in doc.modelspace())),layers=[dict(name=l.dxf.name,flags=l.dxf.flags) for l in doc.layers],blocks=[dict(name=b.name,entities=len(b),types=dict(Counter(e.dxftype() for e in b))) for b in doc.blocks],inserts=[dict(handle=e.dxf.handle,name=e.dxf.name,layer=e.dxf.layer,insert=list(e.dxf.insert),scale=[e.dxf.xscale,e.dxf.yscale,e.dxf.zscale]) for e in doc.modelspace().query('INSERT')])
result=dict(schema=2,source=D['source'],source_sha256=D['source_sha256'],walls=elements,residual=residual,openings=openings,expanded_opening_curves=[r for r in rows if 'parent_insert' in r],coverage=reports,cad_audit=audit,parameters=dict(min_thickness_m=.065,max_thickness_m=.36,min_overlap_m=.045,coverage_tolerance_m=.003),limitations=['Face pairing is interpretation, not architectural approval.','Coverage is line-length coverage, not apartment completion.','VIF/VIS contain stairs, parapets and facade structure; never extruded indiscriminately.','Blocks inventoried; three opening INSERTs recursively decomposed.','Client revisions require explicit reconciliation.'])
(OUT/'architecture.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for f in reports:
    fig,axes=plt.subplots(1,2,figsize=(16,10),layout='constrained')
    for ax in axes:
        for r in rows:
            if r['floor']==f:
                ps=r['points'];ax.plot([p[0] for p in ps],[p[1] for p in ps],color='#778080',lw=.45)
        ax.set_aspect('equal');ax.grid(alpha=.15);ax.set_xlabel('m');ax.set_ylabel('m')
    for e in elements:
        if e['floor']==f:
            ps=e['outline'];axes[1].fill([p[0] for p in ps],[p[1] for p in ps],color='#407d70',alpha=.75)
            p=Polygon(ps).representative_point();axes[1].text(p.x,p.y,e['id'],fontsize=6)
    for r in residual:
        if r['floor']==f:
            ps=r['points'];axes[1].plot([p[0] for p in ps],[p[1] for p in ps],color='#df6926',lw=2)
    for o in openings:
        if o['floor']==f:
            ps=o['points'];axes[1].plot([p[0] for p in ps],[p[1] for p in ps],color='#219ad0',lw=3)
    axes[0].set_title(f+' | CAD original orientado');axes[1].set_title(f+' | Pegadas reconstruídas + CAD\nVerde: paredes; azul: símbolos de vãos; laranja: faces por resolver')
    fig.savefig(OUT/(f+'_comparison.png'),dpi=150);plt.close(fig)
print(json.dumps(reports,indent=2));print('walls',len(elements),'openings',len(openings),'residual',len(residual))
