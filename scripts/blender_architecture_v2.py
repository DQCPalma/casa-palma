"""Execute through live Blender MCP. New file, additional scenes; prior scenes untouched."""
import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/production/revision-02'
TARGET=ROOT/'model/blender/Casa_Palma_3D_Production_v02.blend'
if TARGET.exists(): raise RuntimeError('Refusing to overwrite existing revision')
D=json.loads((ROOT/'model/production/floor_geometry.json').read_text(encoding='utf-8'))
A=json.loads((OUT/'architecture.json').read_text(encoding='utf-8'))
C=json.loads((OUT/'components.json').read_text(encoding='utf-8'))
def mat(name,rgb):
    m=bpy.data.materials.new('R02_'+name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*rgb,1)
    return m
mats={k:mat(k,c) for k,c in {'wall':(.72,.73,.66),'facade_post':(.55,.60,.55),'door_leaf':(.55,.36,.20),'opening_proxy':(.32,.62,.72),'wardrobe_envelope':(.63,.47,.32),'sanitary_envelope':(.89,.90,.86),'slab':(.80,.80,.75),'terrace':(.72,.66,.54),'stair_tread':(.62,.32,.57),'cad':(.15,.24,.23),'residual':(.95,.25,.045),'roof':(.48,.49,.47)}.items()}
def setup(name):
    if name in bpy.data.scenes: raise RuntimeError('Scene already exists '+name)
    s=bpy.data.scenes.new(name);s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1800;s.render.resolution_y=1300;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new(name+'_WORLD');s.world.color=(.94,.94,.91)
    s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.background_type='WORLD'
    s.display.shading.show_shadows=True;s.display.shading.show_cavity=True
    s['validation']='CAD interpretation; ALL vertical dimensions provisional';s['source_sha256']=A['source_sha256']
    return s
def coll(scene,name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def camera(s,position,target,scale):
    c=bpy.data.cameras.new(s.name+'_CAMERA');c.type='ORTHO';c.ortho_scale=scale
    o=bpy.data.objects.new(c.name,c);s.collection.objects.link(o);o.location=position
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();s.camera=o
def lines(c,name,paths,material,width=.008):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=width;cu.bevel_resolution=0
    for points in paths:
        sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
        for p,xyz in zip(sp.points,points):p.co=(*xyz,1)
    o=bpy.data.objects.new(name,cu);c.objects.link(o);cu.materials.append(material);return o
scenes={f:setup('CP_R02_'+f) for f in ['P0','P1']}
collections={f:{} for f in scenes};objects=[]
for e in C['components']:
    f=e['floor'];kind=e['kind']
    if kind not in collections[f]:collections[f][kind]=coll(scenes[f],f+'_R02_'+kind)
    verts=[];idx={};faces=[]
    for tri in e['triangles']:
        face=[]
        for x,y in tri:
            key=(round(x,8),round(y,8))
            if key not in idx:idx[key]=len(verts);verts.append((x,y,e['z']))
            face.append(idx[key])
        a,b,c=[Vector(verts[i]) for i in face]
        if (b-a).cross(c-a).z<0:face.reverse()
        faces.append(face)
    me=bpy.data.meshes.new(e['id']);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(e['id'],me);collections[f][kind].objects.link(ob);me.materials.append(mats[kind])
    mod=ob.modifiers.new('HEIGHT_HYPOTHESIS_EDITABLE','SOLIDIFY');mod.thickness=e['height'];mod.offset=1
    ob['source_handles']=','.join(e['source_handles']);ob['floor']=f;ob['kind']=kind;ob['status']=e['status'];ob['NOT_EXECUTION_APPROVED']=True
    objects.append(ob)
for f,s in scenes.items():
    cad=coll(s,f+'_R02_CAD_TRACE')
    for r in D['curves']+A['expanded_opening_curves']:
        if r['floor']!=f:continue
        if f=='P0' and max(p[1] for p in r['points'])<-2.34:continue
        o=lines(cad,'TRACE_'+r['handle'],[[(p[0],p[1],.012) for p in r['points']]],mats['cad'],.004)
        o['source_handle']=r['handle']
    residual=coll(s,f+'_R02_REVIEW')
    for r in A['residual']:
        if r['floor']==f:
            o=lines(residual,r['id'],[[(p[0],p[1],.03) for p in r['points']]],mats['residual'],.025);o['source_handles']=','.join(r['source_handles'])
    center=(6.2,.5,0) if f=='P0' else (-5.6,-2.4,0)
    camera(s,(center[0]+14,center[1]-18,20),center,17 if f=='P0' else 20)
global_scene=setup('CP_R02_DUPLEX_HYPOTHESIS')
for f,s in scenes.items():
    dest=coll(global_scene,f+'_REGISTERED_PROVISIONAL')
    for ob in s.objects:
        if ob.type=='CAMERA':continue
        duplicate=ob.copy();duplicate.data=ob.data;dest.objects.link(duplicate)
        duplicate.location=Vector(C['registration'][f]);duplicate['registration_status']='working_assumption'
global_scene['registration']=json.dumps(C['registration'])
camera(global_scene,(24,-28,24),(6,-1,2),23)
roof_scene=setup('CP_R02_ROOF_HYPOTHESIS')
for c in global_scene.collection.children:roof_scene.collection.children.link(c)
rc=coll(roof_scene,'ROOF_PROVISIONAL_F06')
r=C['roof'];x0,x1,y0,y1=r['x0'],r['x1'],r['y0'],r['y1'];xm=(x0+x1)/2;dx,dy,dz=C['registration']['P1']
for i,(a,b,za,zb) in enumerate([(x0,xm,r['eaves'],r['ridge']),(xm,x1,r['ridge'],r['eaves'])]):
    me=bpy.data.meshes.new('ROOF_'+str(i));me.from_pydata([(a+dx,y0+dy,za+dz),(b+dx,y0+dy,zb+dz),(b+dx,y1+dy,zb+dz),(a+dx,y1+dy,za+dz)],[],[(0,1,2,3)]);me.materials.append(mats['roof'])
    ob=bpy.data.objects.new(me.name,me);rc.objects.link(ob);ob['status']=r['status'];ob['source']='F06 + provisional envelope; not measured roof'
    mod=ob.modifiers.new('ROOF_THICKNESS_HYPOTHESIS','SOLIDIFY');mod.thickness=.12
camera(roof_scene,(24,-28,24),(6,-1,2),23)
readme=bpy.data.texts.new('R02_README')
readme.write('Revision 02: face-pair walls, restored opening blocks and explicit CAD components.\nOriginal scenes and files retained.\nBlue = opening proxies (heights/types pending). Purple = CAD stair segments with provisional rises; NOT continuous validated stairs.\nAll vertical dimensions, slabs, floor registration and roof are hypotheses.\nSee model/production/revision-02/architecture.json and components.json for source handles and evidence pairs.\n')
bpy.context.window.scene=global_scene
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))
print(json.dumps({'saved':str(TARGET),'components':len(objects),'scenes':[s.name for s in scenes.values()]+[global_scene.name,roof_scene.name]}))
