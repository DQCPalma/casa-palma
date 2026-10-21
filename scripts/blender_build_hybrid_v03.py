"""Run in the verified v1.6 import via Blender MCP. Preserve all prior scenes/files."""
import bpy,json,math
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'model/hybrid-v03'
TARGET=ROOT/'model/blender/Casa_Palma_Master_v03.blend'
if TARGET.exists():raise RuntimeError('Refusing to overwrite existing master v03')
C=json.loads((ROOT/'model/production/revision-02/components.json').read_text())
P=json.loads((OUT/'placement.json').read_text())
assert json.loads((ROOT/'model/web-v16/blender-import-verification.json').read_text())['max_bbox_error_m']<.00003
source={o.get('three_id'):o for o in bpy.data.objects if o.get('three_id')}
def material(name,color,rough=.65):
    m=bpy.data.materials.new('V03_'+name);m.use_nodes=True;m.diffuse_color=(*color,1)
    n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough
    return m
mats={'wall':material('ivory',(.78,.75,.68)),'floor':material('oak',(.42,.29,.17)),'terrace':material('limestone',(.62,.55,.42)),'frame':material('frame',(.17,.16,.13),.3),'glass':material('glass',(.80,.90,.92),.12)}
bs=next(n for n in mats['glass'].node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Transmission Weight'].default_value=.85;bs.inputs['IOR'].default_value=1.45
def collection(parent,name):
    c=bpy.data.collections.new(name);parent.children.link(c);return c
def scene(name):
    s=bpy.data.scenes.new(name);s.unit_settings.system='METRIC';s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.world=bpy.data.worlds.new(name+'_WORLD');s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.72,.80,1,1);bg.inputs['Strength'].default_value=.4
    s['status']='working_assumption_NOT_EXECUTION_APPROVED';return s
master=scene('CP_MASTER_V03');floors={f:collection(master.collection,'V03_'+f) for f in ['P0','P1']}
review=scene('CP_V03_REVIEW');review_col=collection(review.collection,'V03_CONFLICTS_REQUIRING_REVIEW')
for c in floors.values():review.collection.children.link(c)
cats={};checks=[]
def dest(f,room,kind):
    k=(f,room,kind)
    if k not in cats:
        rk=(f,room)
        if rk not in cats:cats[rk]=collection(floors[f],f+'_'+room)
        cats[k]=collection(cats[rk],f+'_'+room+'_'+kind)
    return cats[k]
for e in C['components']:
    if e['kind'] not in ['wall','facade_post','door_leaf','slab','terrace']:continue
    src=bpy.data.objects[e['id']];o=src.copy();o.data=src.data.copy();o.name='V03_CAD_'+e['id'];dest(e['floor'],'architecture',e['kind']).objects.link(o)
    o.location=Vector(C['registration'][e['floor']]);o['cad_component_id']=e['id']
    if e['kind']=='terrace':o.location.z+=.36;o['elevation_status']='web terrace elevation +0.36m, provisional'
    if e['kind'] in ['wall','facade_post','slab','terrace']:
        o.data.materials.clear();o.data.materials.append(mats['wall' if e['kind'] in ['wall','facade_post'] else 'floor' if e['kind']=='slab' else 'terrace'])
    err=max((v.co-w.co).length for v,w in zip(src.data.vertices,o.data.vertices));assert err==0
    checks.append({'object':o.name,'source':src.name,'local_vertex_error_m':err})
R=Matrix.Rotation(-math.pi/2,4,'Z');placed=[]
for p in P['placements']:
    f='P'+str(p['floor']);sc=Vector((*p['scale_origin'],0));S=Matrix.Diagonal((*p['scale'],1))
    transform=Matrix.Translation(Vector(C['registration'][f]))@Matrix.Translation(Vector(p['local_adjustment']))@Matrix.Translation(sc)@S@Matrix.Translation(-sc)@Matrix.Translation(Vector(p['base_translation']))@R
    for sid in p['source_ids']:
        src=source[sid];o=src.copy();o.data=src.data.copy();o.parent=None;o.name='V03_'+sid+'_'+p['assembly']
        target=review_col if p['status']=='conflict_requires_review' else dest(f,src.get('room','interior'),p['kind'])
        target.objects.link(o);o.matrix_world=transform@src.matrix_world
        o['assembly']=p['assembly'];o['status']=p['status'];o['adaptation']=p['adaptation'] or 'none';o['placement_record']='model/hybrid-v03/placement.json';o['NOT_EXECUTION_APPROVED']=True
        placed.append({'object':o.name,'source_id':sid,'assembly':p['assembly'],'expected_world_matrix':[list(row) for row in o.matrix_world],'in_review':target==review_col})
def box(name,lo,hi,col,mat,meta):
    x,y,z=lo;X,Y,Z=hi;me=bpy.data.meshes.new(name);me.from_pydata([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    me.materials.append(mat);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o)
    for k,v in meta.items():o[k]=v
    return o
# Width follows CAD paired symbols. Sill, head and frame type remain hypotheses.
for e in C['components']:
    if e['kind']!='opening_proxy':continue
    reg=C['registration'][e['floor']];pts=e['outline'];x0=min(p[0] for p in pts)+reg[0];x1=max(p[0] for p in pts)+reg[0];y0=min(p[1] for p in pts)+reg[1];y1=max(p[1] for p in pts)+reg[1];z=reg[2]
    col=dest(e['floor'],'architecture','glazing');meta={'source_handles':','.join(e['source_handles']),'cad_component_id':e['id'],'status':'CAD_width_vertical_extent_frame_type_provisional'}
    box('V03_'+e['id']+'_glass',(x0,y0,z+.05),(x1,y1,z+1.95),col,mats['glass'],meta)
    horizontal=(x1-x0)>(y1-y0)
    for j in [0,1]:
        lo=(x0+j*(x1-x0-.04),y0,z) if horizontal else (x0,y0+j*(y1-y0-.04),z)
        hi=(lo[0]+.04,y1,z+2) if horizontal else (x1,lo[1]+.04,z+2)
        box('V03_'+e['id']+'_jamb'+str(j),lo,hi,col,mats['frame'],meta)
        box('V03_'+e['id']+'_rail'+str(j),(x0,y0,z+j*1.96),(x1,y1,z+j*1.96+.04),col,mats['frame'],meta)
# Roof stays on an explicit alternative scene, so the model remains inspectable.
roof=scene('CP_V03_ROOF_HYPOTHESIS')
for c in floors.values():roof.collection.children.link(c)
rc=collection(roof.collection,'V03_ROOF_PENDING')
for src in bpy.data.collections['ROOF_PROVISIONAL_F06'].objects:
    o=src.copy();o.data=src.data.copy();o.name='V03_'+src.name;rc.objects.link(o)
def camera(s,pos,target,scale):
    d=bpy.data.cameras.new(s.name+'_CAM');d.type='ORTHO';d.ortho_scale=scale;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
def light(s):
    d=bpy.data.lights.new(s.name+'_SUN','SUN');d.energy=2;d.angle=.12;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.rotation_euler=(.35,-.5,-.3)
    d=bpy.data.lights.new(s.name+'_FILL','AREA');d.energy=1000;d.shape='DISK';d.size=12;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=(6,-1,13)
for s in [master,review,roof]:camera(s,(24,-28,24),(6,-1,2),23);light(s)
for f in ['P0','P1']:
    s=scene('CP_V03_'+f);s.collection.children.link(floors[f]);z=0 if f=='P0' else 2.8
    camera(s,(20,-20,20+z),(6,-.3 if f=='P0' else -1.3,z),17 if f=='P0' else 20);light(s)
master.view_layers[0].update();review.view_layers[0].update()
for e in placed:
    o=bpy.data.objects[e['object']];err=max(abs(o.matrix_world[i][j]-e['expected_world_matrix'][i][j]) for i in range(4) for j in range(4));e['matrix_error']=err;assert err<1e-5
report={'cad_checks':checks,'web_objects':placed,'copied_web_meshes':len(placed),'review_meshes':sum(e['in_review'] for e in placed),'cad_components':len(checks),'glazing_symbols':13,'status':'provisional_hybrid_not_validated_architecture'}
(OUT/'blender-verification.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
bpy.context.window.scene=bpy.data.scenes['CP_V03_P1']
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))
print(json.dumps({k:v for k,v in report.items() if k not in ['cad_checks','web_objects']}))
