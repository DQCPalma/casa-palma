"""v05 independent production study. Run in Blender after opening v04."""
import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'model/interiors-v05'; OUT.mkdir(exist_ok=True)
TARGET=ROOT/'model/blender/Casa_Palma_Master_v05.blend'
if TARGET.exists(): raise RuntimeError('v05 already exists; do not overwrite implicitly')
(ROOT/'.cache/v05').mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'.cache/v05/pre-v05-live-snapshot.blend'),copy=True)
P=json.loads((ROOT/'model/architecture-v04/parameters.json').read_text()); reg=P['registration']['P1']; R=P['roof']
main=bpy.data.scenes.new('CP_MASTER_V05'); main.unit_settings.system='METRIC'
objects={}; collections={}
def duplicate(src,parent):
 c=bpy.data.collections.new(src.name.replace('V04','V05'));parent.children.link(c);collections[src.name]=c
 for o in src.objects:
  n=o.copy()
  if o.data:n.data=o.data.copy()
  n.name=o.name.replace('V04','V05');c.objects.link(n);n['v04_source']=o.name;objects[o]=n
 for child in src.children:duplicate(child,c)
 return c
for name in ['V04_P0','V04_P1','V04_ROOF_PARAMETRIC']:
 duplicate(bpy.data.collections[name],main.collection)
# Clone cutters even when their collection is absent from pilot scenes.
cut=bpy.data.collections.new('V05_CUTTERS');main.collection.children.link(cut)
for o in list(objects):
 for mod in objects[o].modifiers:
  if mod.type=='BOOLEAN' and mod.object:
   old=mod.object
   if old not in objects:
    n=old.copy();n.data=old.data.copy();n.name=old.name.replace('V04','V05');cut.objects.link(n);n.hide_render=True;objects[old]=n
   mod.object=objects[old]
materials=[]; matrix=[]
def material(name,category,rgb,rough,source,page,application,status='tipo_indicativo_cor_modelo_por_confirmar',metal=0):
 m=bpy.data.materials.new('V05_'+category+'_'+name);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 row=dict(shader=m.name,category=category,material=name,application=application,source=source,pdf_page=page,status=status,color_linear=list(rgb),roughness=rough,metallic=metal,textures='authored procedural; no external licensed image',exact_brand_model=None)
 for k,v in row.items():m[k]=json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) or v is None else v
 materials.append(m);matrix.append(row);return m
pdf='assets/design/developer-specs/MOOD BOARD_Pharma Village_JLL.pdf'
riga=material('Riga_estratificada','A',(.47,.26,.105),.4,pdf,2,'Sala; quartos; hall. Cozinha: distribuicao Riga/Neolith pendente')
deck=material('Riga_deck','A',(.32,.18,.085),.56,pdf,2,'Terraco acessivel; reguas e sentido de estudo')
paint=material('Estuque_pintado','A',(.79,.77,.71),.8,pdf,2,'Paredes interiores; cor exata pendente')
gypsum=material('Gesso_cartonado','A',(.83,.81,.76),.85,pdf,2,'Tetos; hidrofugo em zonas humidas')
lacquer=material('MDF_hidrofugo_lacado','A',(.72,.69,.61),.27,pdf,3,'Frentes cozinha; armarios; rodapes')
stone=material('Pedra_sinterizada_tipo_Neolith','A',(.7,.68,.61),.3,pdf,3,'Bancadas e backsplash cozinha; WCs conforme aplicabilidade')
mineral=material('Porcelanico_limestone_areia','B',(.68,.55,.38),.48,'assets/pool/reference/projecto piscina.png',0,'Piscina e bancos construidos; nao todo o terraco','direcao_visual_aprovada_produto_por_confirmar')
metal=material('Aluminio_antracite','A',(.025,.03,.035),.3,pdf,1,'Caixilharias e estores',metal=.75)
glass=material('Vidro_duplo','A',(.98,.99,1),.025,pdf,1,'Baixa emissividade/argon: especificacao; coating e ferragens ainda nao simulados')
p=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.5
water=material('Agua','B',(.91,.98,.98),.035,'Projeto piscina Casa Palma',0,'Volume de agua 0.72m','visualizacao_parametrica_nao_validacao_hidraulica')
p=next(n for n in water.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.333
linen=material('Linho_areia','C',(.64,.59,.48),.88,'Proposta Casa Palma v05',0,'Estofos decorativos','proposta_decorativa')
# Procedural grain uses metres, not normalized object bounds.
for m in [riga,deck,stone,mineral,linen,water]:
 nt=m.node_tree;n=nt.nodes;l=nt.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED');tex=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(3,85,8) if m in [riga,deck] else (80,80,80) if m==linen else (4,4,4);l.new(tex.outputs['Object'],mapping.inputs[0]);noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1;noise.inputs['Detail'].default_value=3;l.new(mapping.outputs[0],noise.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=.001 if m!=water else .018;l.new(noise.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 if m!=water:
  ramp=n.new('ShaderNodeValToRGB');base=p.inputs['Base Color'].default_value[:];ramp.color_ramp.elements[0].color=tuple(v*.75 for v in base[:3])+(1,);ramp.color_ramp.elements[1].color=base;l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 if m in [riga,deck]:
  brick=n.new('ShaderNodeTexBrick');brick.inputs['Scale'].default_value=1;brick.inputs['Brick Width'].default_value=1.8;brick.inputs['Row Height'].default_value=.16 if m==riga else .12;brick.inputs['Mortar Size'].default_value=.0015;brick.inputs['Mortar Smooth'].default_value=.001;brick.inputs['Color1'].default_value=base;brick.inputs['Color2'].default_value=tuple(v*.78 for v in base[:3])+(1,);brick.inputs['Mortar'].default_value=(.06,.04,.02,1);l.new(tex.outputs['Object'],brick.inputs['Vector']);l.new(brick.outputs['Color'],p.inputs['Base Color'])
# Finish assignment only to semantically identified objects; do not relabel all furniture as contractual.
changes=[]
for old,o in objects.items():
 if o.type!='MESH':continue
 kind=o.get('kind','');a=o.get('assembly','');dest=None
 if kind=='slab':dest=riga
 elif kind=='terrace':dest=deck
 elif kind in ['wall','facade_post']:dest=paint
 elif 'ROOF' in o.name or 'TECHNICAL_BAND' in o.name:dest=gypsum
 if dest:o.data.materials.clear();o.data.materials.append(dest);changes.append(o.name)
 else:
  for i,m in enumerate(o.data.materials):
   if not m:continue
   if 'anthracite' in m.name:o.data.materials[i]=metal
   elif 'clear_glass' in m.name:o.data.materials[i]=glass
   elif any(k in a for k in ['kitchen','island']):
    if 'limestone' in m.name:o.data.materials[i]=stone
    elif 'lacquer' in m.name:o.data.materials[i]=lacquer
   elif 'terrace_bench' in a:
    o.data.materials[i]=mineral if 'limestone' in m.name else linen
# Inset glazing: keep 2m nominal head, lower sill to living floor; retain stairs.
w=next(x for x in P['windows'] if x['id']=='P1_V08');delta=w['source_symbol_y']-w['y'];y=w['source_symbol_y']+reg[1]
for old,o in objects.items():
 if o.get('opening_id')=='P1_V08':
  o.location.y+=delta;o['facade_plane_y']=y;o['status']='CAD_plane_restored_vertical_detail_pending'
  # Frame/glass meshes were built directly in world coordinates.
  if o.type=='MESH':
   if any(k in o.name for k in ['sill','rail_0']):
    for v in o.data.vertices:v.co.z-=.36
   elif any(k in o.name for k in ['jamb','glass','sash','parked_leaf']):
    zs=[v.co.z for v in o.data.vertices];bottom=min(zs)
    for v in o.data.vertices:
     if abs(v.co.z-bottom)<1e-5:v.co.z-=.36
col=collections['V04_P1']
def mesh(name,v,f,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new('V05_'+name,me);col.objects.link(o);me.materials.append(mat);o['status']='working_assumption_detail';return o
def box(name,lo,hi,mat,bevel=0):
 x,y,z=lo;X,Y,Z=hi;o=mesh(name,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
 if bevel:m=o.modifiers.new('Reversible edge detail','BEVEL');m.width=bevel;m.segments=4
 return o
ym=(R['y0']+R['y1'])/2
roof=lambda localy:3-abs(localy-ym)/((R['y1']-R['y0'])/2)
box('P1_V08_lintel_inset',(w['x0']+reg[0],y-.075,reg[2]+2),(w['x1']+reg[0],y+.075,reg[2]+roof(w['source_symbol_y'])),paint)
# Independent pool shell; transparent panel ABOVE retaining wall, not retaining water.
for old,o in list(objects.items()):
 if o.get('assembly')=='P1_pool':
  for c in list(o.users_collection):c.objects.unlink(o)
x0,x1,y0,y1,z=1.95,5.15,-7.78,-5.58,3.16
pool=[]
for name,lo,hi in [('base',(x0,y0,z),(x1,y1,z+.10)),('back',(x0,y0,z+.1),(x1,y0+.1,z+.87)),('front',(x0,y1-.1,z+.1),(x1,y1,z+.87)),('left',(x0,y0+.1,z+.1),(x0+.1,y1-.1,z+.87)),('right',(x1-.1,y0+.1,z+.1),(x1,y1-.1,z+.87))]:
 o=box('POOL_'+name,lo,hi,mineral,.008);o['assembly']='P1_pool_v05';pool.append(o.name)
box('POOL_water',(x0+.101,y0+.101,z+.101),(x1-.101,y1-.101,z+.82),water,.002)
box('POOL_protective_panel',(x0+.1,y1-.05,z+.88),(x1-.1,y1-.035,z+1.16),glass,.002)
box('POOL_bench_underwater',(x0+.1,y0+.1,z+.10),(x1-.1,y0+.46,z+.37),mineral,.018)
# Three entry treads, dimensions hypotheses kept explicit.
for i in range(3):box('POOL_entry_'+str(i),(x1-.65,y1-.45-i*.25,z+.1),(x1-.1,y1-.20-i*.25,z+.64-i*.18),mineral,.01)
# Small upholstery edge refinement on the copied furniture, preserving source placement.
for o in col.all_objects:
 if o.type=='MESH' and any(s in o.get('assembly','') for s in ['sofa','terrace_bench']):
  if any(m and ('linen' in m.name or 'lacquer' in m.name) for m in o.data.materials):
   mod=o.modifiers.new('V05_soft_edges','BEVEL');mod.width=.025;mod.segments=5
# New pilot scene uses only new P1 and roof.
pilot=bpy.data.scenes.new('CP_V05_CYCLES_PILOT');pilot.collection.children.link(col);pilot.collection.children.link(collections['V04_ROOF_PARAMETRIC']);pilot.world=bpy.data.scenes['CP_V04_CYCLES_PILOT'].world.copy();pilot.render.engine='CYCLES';pilot.cycles.device='GPU';pilot.cycles.samples=64;pilot.cycles.use_denoising=True;pilot.render.resolution_x=1600;pilot.render.resolution_y=900;pilot.render.resolution_percentage=100;pilot.render.image_settings.file_format='PNG';pilot.view_settings.exposure=.6
for name,pos,target in [('living',(9.5,3.1,4.35),(5.5,.9,3.65)),('kitchen',(5.5,-.8,4.35),(2.5,1.8,3.65)),('terrace',(7.3,-9.8,6.5),(3.7,-5.3,3.8))]:
 d=bpy.data.cameras.new('V05_'+name);o=bpy.data.objects.new(d.name,d);pilot.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=24
pilot.camera=bpy.data.objects['V05_living'];main.world=pilot.world
bpy.data.libraries.write(str(OUT/'Casa_Palma_Materials_v05.blend'),set(materials),fake_user=True)
(OUT/'finishes.json').write_text(json.dumps(matrix,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
report={'status':'first_production_iteration_not_final','finish_changes':changes,'glazing':{'cad_local_y':w['source_symbol_y'],'v04_local_y':w['y'],'shift_m':delta,'world_y':y,'width':w['x1']-w['x0'],'nominal_clear_height_m':1.91,'roof_height_at_glass':roof(w['source_symbol_y']),'minimum_roof_clearance_over_upper_step_m':1.64,'access_validated':False},'pool':{'outer_bounds':[x0,y0,x1,y1],'inner_size':[3,2],'water_depth_m':.72,'base_z':z,'shell_objects':pool,'structural_validation':False},'pending':['WC exact floor and fixture CAD compatibility','kitchen floor material allocation','premium furniture replacement','blinds and mosquito systems detail','stairs and roof headroom','pool structural design','all exterior assembly fit']}
(OUT/'build-report.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
bpy.context.window.scene=pilot;bpy.ops.wm.save_as_mainfile(filepath=str(TARGET));print(json.dumps(report))
