"""Parametric roof and differentiated facade openings; run from live v03, save new v04."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/architecture-v04';TARGET=ROOT/'model/blender/Casa_Palma_Master_v04.blend'
if TARGET.exists():raise RuntimeError('Refusing overwrite of existing v04')
P=json.loads((OUT/'parameters.json').read_text(encoding='utf-8'));C=json.loads((ROOT/'model/production/revision-02/components.json').read_text(encoding='utf-8'));R=P['roof'];reg=P['registration']['P1'];ym=(R['y0']+R['y1'])/2
def roofz(y):return 2+(1-abs(y-ym)/((R['y1']-R['y0'])/2))
def coll(parent,name):
    c=bpy.data.collections.new(name);parent.children.link(c);return c
def mat(name,rgb,rough=.65,metal=0):
    m=bpy.data.materials.new('V04_'+name);m.use_nodes=True;m.diffuse_color=(*rgb,1);p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
ivory=mat('ivory',(.78,.75,.68));metal=mat('anthracite',(.035,.042,.045),.28,.65);stone=mat('sill_stone',(.58,.53,.44));glass=mat('clear_glass',(.98,.99,1),.018)
p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.5
def scene(name):
    s=bpy.data.scenes.new(name);s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.device='GPU';s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.world=bpy.data.worlds['PILOT_DAYLIGHT'].copy();s.unit_settings.system='METRIC';s['status']='v04_architectural_study_vertical_conflicts_pending';return s
main=scene('CP_MASTER_V04');floors={f:coll(main.collection,'V04_'+f) for f in ['P0','P1']};roofcol=coll(main.collection,'V04_ROOF_PARAMETRIC');cats={}
def dest(f,kind):
    if (f,kind) not in cats:cats[(f,kind)]=coll(floors[f],f+'_V04_'+kind)
    return cats[(f,kind)]
def mesh(name,verts,faces,col,material,meta=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.materials.append(material);o=bpy.data.objects.new(name,me);col.objects.link(o)
    for k,v in (meta or {}).items():o[k]=v
    return o
def box(name,lo,hi,col,material,meta=None):
    x,y,z=lo;X,Y,Z=hi;assert X>x and Y>y and Z>z,(name,lo,hi)
    return mesh(name,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,material,meta)
copied=[];excluded=[];wallchecks=[]
for f in ['P0','P1']:
    for src in bpy.data.scenes['CP_V03_'+f].objects:
        if src.type!='MESH':continue
        # Old generic glazing and misplaced source curtains/steps remain in v03 only.
        if src.name.startswith('V03_P') or src.get('assembly','').startswith('P1_terrace_steps') or 'curtain' in src.get('assembly',''):
            excluded.append(src.name);continue
        kind=src.get('kind','recovered_furniture');assembly=src.get('assembly','')
        if 'stair' in assembly or 'hall_return' in assembly:kind='stairs_and_storage_provisional'
        if any(k in assembly for k in ['terrace','pool','lounge','pergola','barbecue']):kind='terrace_and_pool'
        o=src.copy();o.data=src.data.copy();o.name=src.name.replace('V03_','V04_',1);dest(f,kind).objects.link(o);o['v03_source']=src.name;copied.append(o.name)
        # Retain refined pilot meshes/materials where available, without moving them.
        ps=bpy.data.objects.get('PILOT_'+src.name)
        if ps and src.get('assembly'):
            o.data=ps.data.copy()
            for mod in ps.modifiers:
                if mod.type=='BEVEL':b=o.modifiers.new('V04_SOURCE_BEVEL','BEVEL');b.width=mod.width;b.segments=mod.segments
        if f=='P1' and kind in ['wall','facade_post']:
            # Keep footprint; split at ridge before replacing only vertical extrusion.
            bm=bmesh.new();bm.from_mesh(src.data);bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,ym,0),plane_no=(0,1,0));bm.verts.ensure_lookup_table();bm.verts.index_update()
            base=[tuple(v.co) for v in bm.verts];faces=[tuple(v.index for v in face.verts) for face in bm.faces];boundary=[tuple(v.index for v in e.verts) for e in bm.edges if e.is_boundary];n=len(base)
            verts=base+[(v[0],v[1],roofz(v[1])) for v in base];ff=[tuple(reversed(face)) for face in faces]+[tuple(i+n for i in face) for face in faces]+[(a,b,b+n,a+n) for a,b in boundary];bm.free()
            me=bpy.data.meshes.new(o.name+'_ROOF_PROFILE');me.from_pydata(verts,[],ff);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.materials.append(ivory);o.data=me;o.modifiers.clear();o['height_status']='variable_to_corrected_roof_hypothesis';o['footprint_status']='CAD_XY_retained';wallchecks.append(o.name)
        elif kind=='wall':o.data.materials.clear();o.data.materials.append(ivory)
# Roof slopes parallel to the window/terrace facades, not a rotated old rectangle.
for i,(ya,yb) in enumerate([(R['y0'],ym),(ym,R['y1'])]):
    vv=[(R['x0']+reg[0],ya+reg[1],roofz(ya)+reg[2]),(R['x1']+reg[0],ya+reg[1],roofz(ya)+reg[2]),(R['x1']+reg[0],yb+reg[1],roofz(yb)+reg[2]),(R['x0']+reg[0],yb+reg[1],roofz(yb)+reg[2])]
    o=mesh('V04_ROOF_SLOPE_'+str(i),vv,[(0,1,2,3)],roofcol,ivory,{'ridge_direction':'CAD X, facade-derived','height_status':'2m_eaves_3m_ridge_hypotheses','source_handles':','.join(R['evidence'][:3])});m=o.modifiers.new('ROOF_THICKNESS_REVERSIBLE','SOLIDIFY');m.thickness=R['thickness'];m.offset=1
box('V04_TECHNICAL_BAND',(R['x0']+reg[0],ym+reg[1]-.7,reg[2]+2.76),(R['x1']+reg[0],ym+reg[1]+.7,reg[2]+2.80),roofcol,ivory,{'status':'working_assumption_web_band_1.4m_no_steel_sizing'})
# Differentiated windows: infill beneath/above; glass never fills a door's open passage.
openings=[]
for w in P['windows']:
    f=w['floor'];dx,dy,dz=P['registration'][f];x0=w['x0']+dx;x1=w['x1']+dx;y=w['y']+dy;sill=w['sill']+dz;head=w['head']+dz;isdoor=w['kind']=='sliding_terrace_door';col=dest(f,'doors_and_windows');meta={'opening_id':w['id'],'source_handles':','.join(w['source_handles']),'status':w['status'],'facade_plane_y':y,'kind':w['kind']}
    ceiling=(roofz(w['y']) if f=='P1' else 2.5)+dz
    if w['sill']>.01 and not isdoor:box('V04_'+w['id']+'_spandrel',(x0,y-.075,dz),(x1,y+.075,sill-.025),col,ivory,meta)
    if ceiling>head+.01:box('V04_'+w['id']+'_lintel',(x0,y-.075,head),(x1,y+.075,ceiling),col,ivory,meta)
    # Perimeter frame sits inside the CAD opening width.
    fw=.045
    for j,x in enumerate([x0,x1-fw]):box('V04_'+w['id']+'_jamb_'+str(j),(x,y-.04,sill),(x+fw,y+.04,head),col,metal,meta)
    for j,z in enumerate([sill,head-fw]):box('V04_'+w['id']+'_rail_'+str(j),(x0,y-.04,z),(x1,y+.04,z+fw),col,metal,meta)
    spans=[(x0+fw,x0+(x1-x0)*.25),(x1-(x1-x0)*.25,x1-fw)] if isdoor else [(x0+fw,(x0+x1)/2-.018),((x0+x1)/2+.018,x1-fw)]
    for j,(a,b) in enumerate(spans):
        for k,yy in enumerate([y-.009,y+.009]):box('V04_'+w['id']+'_glass_'+str(j)+'_'+str(k),(a,yy-.003,sill+fw),(b,yy+.003,head-fw),col,glass,meta)
        for k,x in enumerate([a,b-.035]):box('V04_'+w['id']+'_sash_'+str(j)+'_'+str(k),(x,y-.035,sill+fw),(x+.035,y+.035,head-fw),col,metal,meta)
    if isdoor:
        # Parked sliding leaves in a second track, central half stays open.
        for j,(a,b) in enumerate(spans):
            box('V04_'+w['id']+'_parked_leaf_'+str(j),(a,y+.045,sill+fw),(b,y+.051,head-fw),col,glass,meta)
        meta['status']='threshold_and_clear_headroom_CONFLICT_1.55m_clear'
    box('V04_'+w['id']+'_sill',(x0-.015,y-.12,sill-.025),(x1+.015,y+.12,sill),col,stone,meta)
    if not isdoor:
        # Recess/roller cassette only; shade remains retracted, dimensions provisional.
        box('V04_'+w['id']+'_blackout_cassette',(x0+.03,y-.10,head-.10),(x1-.03,y-.04,head-.045),col,metal,{**meta,'status':'retracted_blind_placeholder_dimensions_provisional'})
    openings.append({'id':w['id'],'world_y':y,'width':x1-x0,'sill':sill,'head':head,'clear_passage_width':(x1-x0)/2 if isdoor else None,'clear_height':head-sill-2*fw,'plane_shift':w['y']-w['source_symbol_y']})
# Three treads retain the measured CAD stations; rise stays a separate parameter.
w=next(w for w in P['windows'] if w['id']=='P1_V08');x0=w['x0']+reg[0];x1=w['x1']+reg[0];yend=w['y']+reg[1];staircol=dest('P1','terrace_steps_pending_levels')
for i in range(3):
    y1=yend+(3-i)*.26;y0=y1-.26
    box('V04_TERRACE_STEP_'+str(i+1),(x0,y0,reg[2]),(x1,y1,reg[2]+(i+1)*.12),staircol,stone,{'source_handles':P['terrace']['step_lines'][i],'rise_status':'0.12m_hypothesis','tread_status':'CAD_0.26m','headroom_conflict':True})
# Bridge only the existing 0.20m strip between facade and terrace; no wall movement.
box('V04_THRESHOLD_LANDING',(x0,yend-.201,reg[2]),(x1,yend,reg[2]+.36),staircol,stone,{'status':'provisional_landing_bridge_existing_terrace_level'})
def camera(s,name,pos,target,scale=None):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=22
    if scale:d.type='ORTHO';d.ortho_scale=scale
    s.camera=o;return o
camera(main,'V04_DUPLEX_CAM',(24,-28,24),(6,-1,2),23)
for f in ['P0','P1']:
    s=scene('CP_V04_'+f);s.collection.children.link(floors[f]);src=bpy.data.scenes['CP_V03_'+f].camera;o=bpy.data.objects.new('V04_AXON_'+f,src.data.copy());s.collection.objects.link(o);o.location=src.location.copy();o.rotation_euler=src.rotation_euler.copy();s.camera=o
pilot=scene('CP_V04_CYCLES_PILOT');pilot.collection.children.link(floors['P1']);pilot.collection.children.link(roofcol);pilot.cycles.samples=48;pilot.render.resolution_x=1280;pilot.render.resolution_y=900;pilot.view_settings.exposure=.6
for name in ['living','kitchen']:
    src=bpy.data.objects['PILOT_'+name];o=bpy.data.objects.new('V04_PILOT_'+name,src.data.copy());pilot.collection.objects.link(o);o.matrix_world=src.matrix_world.copy()
pilot.camera=bpy.data.objects['V04_PILOT_living']
camera(pilot,'V04_TERRACE_INTERIOR',(6.05,.65,4.35),(6.04,-2.4,4.0))
camera(pilot,'V04_TERRACE_EXTERIOR',(6.05,-5.0,4.65),(6.04,-1.8,4.1))
camera(pilot,'V04_THRESHOLD_DETAIL',(7.9,-3.6,4.1),(6.0,-2.1,3.15))
roofscene=scene('CP_V04_ROOF_AXON');roofscene.collection.children.link(floors['P1']);roofscene.collection.children.link(roofcol);camera(roofscene,'V04_ROOF_CAM',(20,-20,20),(6,-.5,3),20)
text=bpy.data.texts.new('V04_README');text.write('V04: corrected roof X ridge; new glazing replaces generic v03 panels. All originals retained.\nIMPORTANT: 2m eaves measured above living floor, per client. Terrace +0.36m remains unverified, leaving insufficient clear height at sliding door. Do not consider access validated.\nSee docs/ARCHITECTURE_V04.md and model/architecture-v04/parameters.json.\n')
(OUT/'build-report.json').write_text(json.dumps({'copied_objects':copied,'excluded_v03_objects':excluded,'profiled_CAD_walls':wallchecks,'openings':openings,'roof_direction':[1,0,0],'level_conflict':'2m living-floor eaves vs +0.36m landing; clearance pending'},indent=2)+'\n',newline='\n')
bpy.context.window.scene=bpy.data.scenes['CP_V04_P1'];bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))
print('Saved v04: corrected roof and 13 differentiated openings; terrace clear-height conflict explicit.')
