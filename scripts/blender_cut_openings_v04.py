"""Non-destructive real openings on CAD copies; cutter dimensions follow registry."""
import bpy,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04';P=json.loads((OUT/'parameters.json').read_text(encoding='utf-8'))
col=bpy.data.collections.new('V04_REVERSIBLE_OPENING_CUTTERS');bpy.data.scenes['CP_MASTER_V04'].collection.children.link(col);records=[]
for w in P['windows']:
    dx,dy,dz=P['registration'][w['floor']];x0=w['x0']+dx;x1=w['x1']+dx;y=w['y']+dy;z0=w['sill']+dz;z1=w['head']+dz
    vs=[(x0,y-.26,z0),(x1,y-.26,z0),(x1,y+.26,z0),(x0,y+.26,z0),(x0,y-.26,z1),(x1,y-.26,z1),(x1,y+.26,z1),(x0,y+.26,z1)];me=bpy.data.meshes.new('CUT_'+w['id']);me.from_pydata(vs,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();o=bpy.data.objects.new('V04_CUT_'+w['id'],me);col.objects.link(o);o.hide_render=True;o.display_type='WIRE';o.hide_set(True);o['source_handles']=','.join(w['source_handles'])
    for wall in bpy.data.scenes['CP_V04_'+w['floor']].objects:
        if wall.get('kind') not in ['wall','facade_post']:continue
        pts=[wall.matrix_world@Vector(p) for p in wall.bound_box]
        if max(p.x for p in pts)<=x0 or min(p.x for p in pts)>=x1 or max(p.y for p in pts)<=y-.26 or min(p.y for p in pts)>=y+.26:continue
        m=wall.modifiers.new('OPENING_'+w['id'],'BOOLEAN');m.operation='DIFFERENCE';m.object=o
        solvers=[i.identifier for i in m.bl_rna.properties['solver'].enum_items];m.solver='EXACT' if 'EXACT' in solvers else solvers[0]
        records.append({'wall':wall.name,'opening':w['id'],'modifier':m.name,'status':'non_destructive_CAD_width_cut'})
(OUT/'opening-cuts.json').write_text(json.dumps(records,indent=2)+'\n',newline='\n');print('Reversible cuts',len(records))
