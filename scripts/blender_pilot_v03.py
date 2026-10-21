"""Separate material/detail study; does not alter hybrid/reference meshes."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/hybrid-v03'
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v03.blend'
if 'CP_V03_CYCLES_PILOT' in bpy.data.scenes:raise RuntimeError('Pilot already exists')
s=bpy.data.scenes.new('CP_V03_CYCLES_PILOT');s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True
s.render.resolution_x=1280;s.render.resolution_y=900;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.unit_settings.system='METRIC'
pref=bpy.context.preferences.addons['cycles'].preferences
devices=[i.identifier for i in pref.bl_rna.properties['compute_device_type'].enum_items]
try:
    pref.compute_device_type='OPTIX';pref.refresh_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU'
except TypeError:s.cycles.device='CPU'
s['status']='material_and_detail_pilot_NOT_final_4K_NOT_architecture_validation'
col=bpy.data.collections.new('PILOT_P1_EDITABLE_COPIES');s.collection.children.link(col)
def pbr(name,a,b,kind):
    m=bpy.data.materials.new('PILOT_'+name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=next(n for n in n if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.75 if kind=='fabric' else .42
    uv=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(3,65,4) if kind=='wood' else (90,90,90) if kind=='fabric' else (3,3,3)
    l.new(uv.outputs['Object'],mapping.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3;noise.inputs['Detail'].default_value=3;l.new(mapping.outputs[0],noise.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(*a,1);ramp.color_ramp.elements[1].position=.8;ramp.color_ramp.elements[1].color=(*b,1);l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0005 if kind=='fabric' else .001;l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal'])
    if kind=='fabric':p.inputs['Sheen Weight'].default_value=.25
    m['status']='procedural_PBR_study_not_manufacturer_specification';return m
mats={'wood':pbr('oak',(.24,.13,.06),(.47,.30,.15),'wood'),'linen':pbr('linen',(.48,.42,.32),(.68,.61,.49),'fabric'),'stone':pbr('limestone',(.53,.48,.39),(.72,.66,.55),'stone'),'ivory':pbr('warm_lacquer',(.73,.70,.64),(.78,.75,.69),'stone'),'sage':pbr('sage_linen',(.17,.23,.15),(.29,.36,.24),'fabric')}
refined=[];copies=[]
for src in list(bpy.data.scenes['CP_V03_P1'].objects)+list(bpy.data.collections['V03_ROOF_PENDING'].objects):
    if src.type!='MESH':continue
    o=src.copy();o.data=src.data.copy();o.name='PILOT_'+src.name;col.objects.link(o);o['pilot_source']=src.name;copies.append(o)
    for i,m in enumerate(o.data.materials):
        key=next((k for k in mats if m and (m.name.startswith('WEB_'+k+'_') or (k=='wood' and m.name=='V03_oak'))),None)
        if key:o.data.materials[i]=mats[key]
    assembly=o.get('assembly','')
    if assembly in ['P1_sofa','P1_kitchen_base','P1_kitchen_tall','P1_island','P1_coffee_table','P1_dining_table']:
        # Source boxes have split vertices per face; weld before rounding edges.
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
        be=o.modifiers.new('PILOT_SOFT_EDGES','BEVEL');be.width=.045 if assembly=='P1_sofa' else .004;be.segments=6 if assembly=='P1_sofa' else 3
        be.limit_method='ANGLE';be.use_clamp_overlap=True
        o['refinement']='Welded source and reversible bevel; prototype furnishing, not final product model';refined.append(o.name)
        for p in o.data.polygons:p.use_smooth=True
# Natural light from a procedural sky through the interpreted glazing and roof.
s.world=bpy.data.worlds.new('PILOT_DAYLIGHT');s.world.use_nodes=True;n=s.world.node_tree.nodes;l=s.world.node_tree.links;bg=next(n for n in n if n.type=='BACKGROUND')
sky=n.new('ShaderNodeTexSky');available=[i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items];sky.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in available else available[0]
if hasattr(sky,'sun_elevation'):sky.sun_elevation=.55
if hasattr(sky,'sun_rotation'):sky.sun_rotation=-.7
bg.inputs['Strength'].default_value=.35;l.new(sky.outputs['Color'],bg.inputs['Color'])
d=bpy.data.lights.new('PILOT_WINDOW_FILL','AREA');d.energy=120;d.shape='DISK';d.size=3;o=bpy.data.objects.new(d.name,d);col.objects.link(o);o.location=(6,5,4.2);o.rotation_euler=(Vector((6,0,4))-o.location).to_track_quat('-Z','Y').to_euler()
views=json.loads((ROOT/'model/web-v16/scene.json').read_text())['views']
def conv(p):return Vector((11.090190819-p[2],4.016644319-p[0],p[1]))
for v in views:
    if v['id'] not in ['living','kitchen']:continue
    d=bpy.data.cameras.new('PILOT_'+v['id']);d.lens=22;d.clip_start=.05;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=conv(v['pos']);o.rotation_euler=(conv(v['target'])-o.location).to_track_quat('-Z','Y').to_euler()
for name,pos,target in [('living',(9.5,3.1,4.35),(5.5,.9,3.65)),('kitchen',(5.5,-.8,4.35),(2.5,1.8,3.65))]:
    o=bpy.data.objects['PILOT_'+name];o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
s.camera=bpy.data.objects['PILOT_living'];bpy.context.window.scene=s
(OUT/'pilot-verification.json').write_text(json.dumps({'engine':s.render.engine,'device':s.cycles.device,'samples':s.cycles.samples,'resolution':[1280,900],'copied_meshes':len(copies),'refined_meshes':refined,'procedural_materials':[m.name for m in mats.values()],'limitations':['Initial procedural material and edge-detail study, not final manufacturer furniture.','Roof, glazing heights and floor alignment remain hypotheses.','Natural-light study is not a daylight compliance calculation.']},indent=2)+'\n',newline='\n')
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Pilot scene saved; '+str(len(refined))+' independently refined meshes')
