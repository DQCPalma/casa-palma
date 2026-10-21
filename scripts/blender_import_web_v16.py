"""Import a structured Three.js scene; retain all meshes and parent matrices."""
import bpy,json,math
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/web-v16'
TARGET=ROOT/'model/blender/Casa_Palma_Web_v16_Imported.blend'
if TARGET.exists():raise RuntimeError('Refusing to overwrite imported reference')
D=json.loads((OUT/'scene.json').read_text(encoding='utf-8'))
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));CI=C.inverted()
def matrix(a):return Matrix([a[i:i+4] for i in range(0,16,4)]).transposed()
def xyz(v):return C.to_3x3()@Vector(v)
def room(n):
    f=n['floor'];ls=n.get('userData',{}).get('migration',{}).get('sourceLines',[]);ln=ls[-1] if ls else 0
    if f=='roof':return 'cobertura'
    if f is None:return 'envolvente'
    if f==0:
        if ln==47:return 'suite_casal'
        if 49<=ln<=50:return 'quarto_criancas'
        if 52<=ln<=54:return 'wc_criancas'
        if 55<=ln<=57:return 'wc_casal'
        if 60<=ln<=84:return 'hall_escada_arrumacao'
        return 'arquitetura_P0'
    if 109<=ln<=118:return 'sala'
    if 121<=ln<=123:return 'jantar'
    if 125<=ln<=128:return 'escritorio'
    if 131<=ln<=134:return 'cozinha'
    if ln==135:return 'wc_social'
    if 137<=ln<=139:return 'bancada_janela'
    if 142<=ln<=165:return 'terraco'
    return 'arquitetura_P1'
def category(n):
    cs=n.get('userData',{}).get('migration',{}).get('contexts',[]);names=[c['name'] for c in cs]
    if 'wall' in names:return 'paredes_web_provisorias'
    if 'windowPanel' in names:return 'caixilharia'
    if 'rail' in names:return 'guardas'
    if 'plant' in names or 'artwork' in names:return 'decoracao'
    if 'fitting' in names or 'shower' in names:return 'sanitarios'
    if 'curtain' in names:return 'cortinados'
    return 'objetos'
def configure(s):
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1;s.render.engine='CYCLES';s.cycles.samples=24
    s.render.resolution_x=1280;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
    s.world=bpy.data.worlds.new(s.name+'_WORLD');s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs['Color'].default_value=(.70,.78,.88,1);bg.inputs['Strength'].default_value=.65
    s['source_sha256']=D['source_sha256'];s['geometry_status']='Exact web geometry, provisional architecture; not CAD validated'
scene=bpy.data.scenes.new('WEB_V16_COMPLETE');configure(scene)
collections={};floors={}
for f in ['0','1','roof','None']:
    co=bpy.data.collections.new('WEB_'+f);scene.collection.children.link(co);floors[f]=co
for n in D['nodes']:
    key=(str(n['floor']),room(n),category(n))
    if key not in collections:
        co=bpy.data.collections.new('WEB_'+key[0]+'_'+key[1]+'_'+key[2]);floors[key[0]].children.link(co);collections[key]=co
textures={}
for t in D['textures']:
    im=bpy.data.images.load(str(OUT/t['file']),check_existing=True);im.pack();textures[t['id']]=(im,t)
materials={}
for m in D['materials']:
    mat=bpy.data.materials.new('WEB_'+m['name']+'_'+m['id'][:8]);mat.use_nodes=True
    p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');rgb=m.get('color') or [1,1,1]
    p.inputs['Base Color'].default_value=(*rgb,1);mat.diffuse_color=(*rgb,m.get('opacity',1))
    p.inputs['Roughness'].default_value=m.get('roughness',.75);p.inputs['Metallic'].default_value=m.get('metalness',0)
    if m.get('transparent'):
        p.inputs['Alpha'].default_value=m['opacity']
    if m.get('map'):
        im,t=textures[m['map']];nodes=mat.node_tree.nodes;links=mat.node_tree.links
        uv=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(*t['repeat'],1)
        tex=nodes.new('ShaderNodeTexImage');tex.image=im
        mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*rgb,1)
        links.new(uv.outputs['UV'],mapping.inputs[0]);links.new(mapping.outputs['Vector'],tex.inputs['Vector']);links.new(tex.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],p.inputs['Base Color'])
    mat['three_material_id']=m['id'];materials[m['id']]=mat
geo={g['id']:g for g in D['geometries']};objects={};checks=[]
for n in D['nodes']:
    key=(str(n['floor']),room(n),category(n));data=None
    if n.get('geometry'):
        g=geo[n['geometry']];ps=g['position'];verts=[xyz(ps[i:i+3]) for i in range(0,len(ps),3)];idx=g['index'] or list(range(len(verts)));faces=[idx[i:i+3] for i in range(0,len(idx),3)]
        data=bpy.data.meshes.new('WEB_G_'+n['id']);data.from_pydata(verts,[],faces);data.update()
        for mid in n['materials']:data.materials.append(materials[mid])
        for group in g['groups']:
            for p in data.polygons[group['start']//3:(group['start']+group['count'])//3]:p.material_index=min(group['materialIndex'],len(n['materials'])-1)
        if g.get('uv'):
            uv=data.uv_layers.new(name='UVMap')
            for l in data.loops:uv.data[l.index].uv=g['uv'][2*l.vertex_index:2*l.vertex_index+2]
        if g.get('normal'):
            normals=[xyz(g['normal'][i:i+3]) for i in range(0,len(g['normal']),3)]
            for p in data.polygons:p.use_smooth=True
            data.normals_split_custom_set_from_vertices(normals)
    elif n.get('light') and n['type'] in ['PointLight','DirectionalLight']:
        l=n['light'];data=bpy.data.lights.new('WEB_L_'+n['id'],'POINT' if n['type']=='PointLight' else 'SUN');data.color=l['color'];data.energy=l['intensity']*(18 if n['type']=='PointLight' else 1)
        if n['type']=='PointLight':data.shadow_soft_size=.09
    o=bpy.data.objects.new('WEB_'+n['id']+'_'+(n['name'] or room(n)),data);collections[key].objects.link(o);objects[n['id']]=o
    o['three_id']=n['id'];o['source_sha256']=D['source_sha256'];o['source_lines']=json.dumps(n.get('userData',{}).get('migration',{}).get('sourceLines',[]));o['semantic_contexts']=json.dumps(n.get('userData',{}).get('migration',{}).get('contexts',[]))
    o['floor']=str(n['floor']);o['room']=room(n);o['category']=category(n);o['status']='recovered_web_v16_provisional_not_CAD'
    if n['parent']:o.parent=objects[n['parent']]
    o.matrix_basis=C@matrix(n['matrix'])@CI
    if n.get('light') and n['type']=='DirectionalLight':
        target=xyz(n['light'].get('target') or [0,0,0]);o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
scene.view_layers[0].update()
for n in D['nodes']:
    if not n.get('geometry'):continue
    o=objects[n['id']];actual=[o.matrix_world@v.co for v in o.data.vertices]
    expected=[xyz([x,y,z]) for x in [n['worldBounds'][0][0],n['worldBounds'][1][0]] for y in [n['worldBounds'][0][1],n['worldBounds'][1][1]] for z in [n['worldBounds'][0][2],n['worldBounds'][1][2]]]
    err=max(abs(fn(p[i] for p in actual)-fn(p[i] for p in expected)) for fn in [min,max] for i in range(3))
    assert err<.00003,(n['id'],err)
    checks.append({'id':n['id'],'bbox_error_m':err,'triangles':len(o.data.polygons)})
def cam(s,name,pos,target,ortho=None):
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    else:data.type='PERSP';data.lens=24.5
    s.camera=o;return o
cam(scene,'WEB_AXON',(18,10,17),(5,-4,1.5),23)
for f in ['0','1']:
    s=bpy.data.scenes.new('WEB_V16_PISO_'+f);configure(s);s.collection.children.link(floors[f])
    # Existing global sun/fill; no architectural surroundings.
    for o in objects.values():
        if o.type=='LIGHT' and o.data.type=='SUN':s.collection.objects.link(o)
    cam(s,'WEB_AXON_P'+f,(18,9,18),(5 if f=='1' else 2.75,-4.7,2.8 if f=='1' else 0),20 if f=='1' else 15)
for v in D['views']:cam(scene,'WEB_VIEW_'+v['id'],xyz(v['pos']),xyz(v['target']))
scene.camera=bpy.data.objects['WEB_AXON']
report={'meshes':len(checks),'triangles':sum(c['triangles'] for c in checks),'materials':len(materials),'textures':len(textures),'axis_conversion':'(x,y,z) Three -> (x,-z,y) Blender; determinant +1','max_bbox_error_m':max(c['bbox_error_m'] for c in checks),'mesh_checks':checks,'limitations':['Lighting energies adapted; not photometric equivalence.','All source geometry provisional; source meters are nominal.']}
(OUT/'blender-import-verification.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
bpy.context.window.scene=bpy.data.scenes['WEB_V16_PISO_1']
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))
print(json.dumps({k:v for k,v in report.items() if k!='mesh_checks'}))
