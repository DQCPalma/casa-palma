"""Run via Blender MCP. Adds production scenes; never changes source geometry."""
import bpy, json, math
from pathlib import Path
from collections import defaultdict
from mathutils import Quaternion, Vector

ROOT=Path(__file__).resolve().parents[1]
TARGET=ROOT/'model/blender/Casa_Palma_3D_Production.blend'
DATA=json.loads((ROOT/'model/production/floor_geometry.json').read_text(encoding='utf-8'))
if TARGET.exists():
    raise RuntimeError('Production file exists; choose a new revision rather than overwrite.')
if any(n in bpy.data.scenes for n in ['CP_PLANTAS_2D','CP_VOLUME_ESTUDO']):
    raise RuntimeError('Production scenes already exist; inspect before rebuilding.')

def material(name, rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    node=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Roughness'].default_value=.8
    return m
wall=material('CP_CAD_WALL',(0.08,.19,.16))
line=material('CP_CAD_DETAIL',(.37,.43,.41))
dim=material('CP_CAD_DIMENSION',(.55,.22,.035))
volume=material('CP_PREVIEW_HEIGHT_UNVALIDATED',(.68,.70,.60))

offsets={}
for f,dest in [('P0',-7.0),('P1',7.0)]:
    pts=[p for r in DATA['curves'] if r['floor']==f for p in r['points']]
    xmin,xmax=min(p[0] for p in pts),max(p[0] for p in pts)
    ymin,ymax=min(p[1] for p in pts),max(p[1] for p in pts)
    offsets[f]=(dest-(xmin+xmax)/2,-(ymin+ymax)/2)
def shift(p,f):
    return (p[0]+offsets[f][0],p[1]+offsets[f][1],p[2] if len(p)>2 else 0)
def collection(scene,name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def curve(coll,name,paths,mat,width=.009):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=width;cu.bevel_resolution=0
    for path in paths:
        sp=cu.splines.new('POLY');sp.points.add(len(path)-1)
        for p,xyz in zip(sp.points,path):p.co=(*xyz,1)
    ob=bpy.data.objects.new(name,cu);coll.objects.link(ob);cu.materials.append(mat)
    ob['display_line_radius_m']=width
    return ob
def text(coll,name,body,location,size=.25,mat=wall):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.size=size
    ob=bpy.data.objects.new(name,cu);coll.objects.link(ob);ob.location=location;cu.materials.append(mat)
    return ob
def setup(scene):
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    scene['source_sha256']=DATA['source_sha256']
    scene['scale_status']=DATA['scale_status']
    scene['floor_alignment']='SIDE_BY_SIDE_PRESENTATION_NOT_VERTICAL_REGISTRATION'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL'
    scene.display.shading.background_type='WORLD'
    scene.world=bpy.data.worlds.new(scene.name+'_WORLD');scene.world.color=(.94,.94,.91)
    scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
    scene.render.resolution_x=1800;scene.render.resolution_y=1200;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='Standard'
def camera(scene,location,target,ortho):
    ca=bpy.data.cameras.new(scene.name+'_CAMERA');ca.type='ORTHO';ca.ortho_scale=ortho
    ob=bpy.data.objects.new(ca.name,ca);scene.collection.objects.link(ob);ob.location=location
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();scene.camera=ob
    return ob

plan=bpy.data.scenes.new('CP_PLANTAS_2D');setup(plan)
groups={f:collection(plan,f+'_CAD_2D') for f in ['P0','P1']}
for f in groups:
    by_layer=defaultdict(list)
    for row in DATA['curves']:
        if row['floor']==f:by_layer[row['layer']].append(row)
    for layer,rows in by_layer.items():
        ob=curve(groups[f],f+'_'+layer,[list(map(lambda p:shift(p,f),r['points'])) for r in rows],wall if layer=='_PAREDES' else line,.012 if layer=='_PAREDES' else .005)
        ob['source_handles']=','.join(r['handle'] for r in rows);ob['floor']=f;ob['source_layer']=layer
    x=-12.4 if f=='P0' else 1.7
    text(groups[f],f+'_TITLE','PISO '+f[1]+' | '+('QUARTOS / ENTRADA' if f=='P0' else 'SALA / COZINHA / TERRACO'),(x,8.3,0),.32)
annotations=collection(plan,'COTAS_CAD_35')
for d in DATA['dimensions']:
    f=d['floor'];p,q=[shift(v,f) for v in d['points']]
    curve(annotations,'DIM_'+d['handle'],[[shift(p,f) for p in path] for path in d['display_paths']],dim,.006)
    pos=shift(d['label_position'],f)
    ob=text(annotations,'LABEL_'+d['handle'],d['labels'][0] if d['labels'] else f'{d["measurement"]:.2f}',(pos[0],pos[1],.04),.17,dim)
    ob['source_handle']=d['handle'];ob['measured_m']=d['measurement']
notes=collection(plan,'LEGENDA')
text(notes,'TITLE','CASA PALMA | BASE CAD POR PISO',(-12.4,9.4,0),.48)
text(notes,'NOTE','Cotas CAD em metros | orientacao e deslocamento reversiveis | alturas e niveis por validar',(-12.4,-8.4,0),.22)
text(notes,'COMMON','P0 inclui linhas da circulacao comum; nao integram a area privativa.',(-12.4,-8.9,0),.20)
camera(plan,(0,.3,40),(0,.3,0),31)

study=bpy.data.scenes.new('CP_VOLUME_ESTUDO');setup(study)
for coll in groups.values():study.collection.children.link(coll)
solids={f:collection(study,f+'_PAREDES_FECHADAS_ALTURA_HIPOTESE') for f in groups}
for poly in DATA['footprints']:
    f=poly['floor'];pts=[shift(p,f) for p in poly['outline'][:-1]]
    me=bpy.data.meshes.new(poly['id']);me.from_pydata(pts,[],[list(range(len(pts)))]);me.update()
    ob=bpy.data.objects.new(poly['id'],me);solids[f].objects.link(ob);me.materials.append(volume)
    mod=ob.modifiers.new('ALTURA_PROVISORIA_F05_F06','SOLIDIFY');mod.thickness=DATA['preview_heights'][f];mod.offset=1
    ob['source_handles']=','.join(poly['source_handles']);ob['footprint_area_m2']=poly['area_m2']
    ob['height_status']=DATA['height_status'];ob['NOT_EXECUTION_APPROVED']=True
review=collection(study,'CONTORNOS_ABERTOS_POR_REVER')
for f,r in DATA['unresolved'].items():
    curve(review,f+'_OPEN_WALL_PATHS',[[shift(p,f) for p in path] for path in r['dangle_lines']],dim,.018)
camera(study,(25,-32,32),(0,0,0),33)
study['incomplete_geometry']='Only 10 closed CAD footprints; 54 open branches unresolved. No lintels, roof or floor elevations inferred.'
readme=bpy.data.texts.new('CASA_PALMA_PRODUCTION_README')
readme.write('SCENES\nCP_PLANTAS_2D: separated floors and 35 CAD dimension references.\nCP_VOLUME_ESTUDO: 10 closed wall footprints with reversible height modifiers.\nOriginal Scene retained unchanged.\n\nSCALE: 1 drawing unit = 1m, calibrated with nominal dimensions; not as-built approval.\nHEIGHTS: P0=2.5m, P1=2.0m LOWER ENVELOPE: existing F05/F06 working assumptions only.\nFloors side by side: vertical registration, slabs, roof, door/window heights unresolved.\nOrange open paths require manual topology review.\n')
bpy.context.window.scene=plan
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.region_3d.view_perspective='ORTHO';space.region_3d.view_rotation=Quaternion((1,0,0,0))
            space.region_3d.view_location=(0,0,0);space.region_3d.view_distance=31
            space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.shading.background_type='WORLD'
            space.overlay.show_floor=False;space.overlay.show_axis_x=False;space.overlay.show_axis_y=False
            space.clip_start=.01;space.clip_end=1000
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))
print(json.dumps({'saved':str(TARGET),'scenes':[s.name for s in bpy.data.scenes],
                  'plan_objects':len(plan.objects),'study_objects':len(study.objects),'wall_footprints':len(DATA['footprints']),
                  'presentation_offsets':offsets},ensure_ascii=False))
