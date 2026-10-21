"""Second v05 pass: authored detail, physical sink, plants and pilot lighting."""
import bpy,bmesh,math,random,json
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/interiors-v05';col=bpy.data.collections['V05_P1'];s=bpy.data.scenes['CP_V05_CYCLES_PILOT'];random.seed(51)
if bpy.data.objects.get('V05_DETAIL_SINK_bottom'):raise RuntimeError('Detail already built')
def mat(n):return bpy.data.materials['V05_'+n]
stone=mat('A_Pedra_sinterizada_tipo_Neolith');linen=mat('C_Linho_areia');mineral=mat('B_Porcelanico_limestone_areia');metal=mat('A_Aluminio_antracite')
def newmat(name,color,rough,metallic=0):
 m=bpy.data.materials.new('V05_C_'+name);m.use_nodes=True;p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metallic;m['category']='C';m['status']='authored_visual_placeholder';m['source']='Casa Palma procedural geometry v05';m['textures']='none';return m
leaf=newmat('Foliage',(.095,.17,.047),.48);bark=newmat('Branches',(.13,.075,.028),.8);dark=newmat('Black_equipment',(.012,.015,.018),.28,.5)
def mesh(name,v,f,material):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();o=bpy.data.objects.new('V05_DETAIL_'+name,me);col.objects.link(o);me.materials.append(material);o['status']='proposed_detail_dimensions_pending';o['source']='authored bpy v05';return o
def box(name,lo,hi,material,bevel=.003):
 x,y,z=lo;X,Y,Z=hi;o=mesh(name,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material)
 if bevel:m=o.modifiers.new('Edge radius','BEVEL');m.width=bevel;m.segments=4
 return o
def curve(name,points,radius,material):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.bevel_depth=radius;d.bevel_resolution=3;sp=d.splines.new('POLY');sp.points.add(len(points)-1)
 for p,v in zip(sp.points,points):p.co=(*v,1)
 o=bpy.data.objects.new('V05_DETAIL_'+name,d);col.objects.link(o);d.materials.append(material);o['status']='proposed_decorative_detail';return o
# Replace source foliage blobs with curved thin leaves and connected stems.
for assembly,centre in [('P1_plant_458',(4.59,3.6166,2.8)),('P1_plant_622',(5.15,-5.15,3.16))]:
 group=[o for o in col.all_objects if o.get('assembly')==assembly]
 for o in group:
  if any(m and 'leaf' in m.name for m in o.data.materials) or any(m and 'oak' in m.name for m in o.data.materials):
   for c in list(o.users_collection):c.objects.unlink(o)
  elif assembly=='P1_plant_622':o.location.y+=2.393355
 x,y,z=centre
 for k in range(9):
  ang=k*2.399;end=Vector((x+.24*math.cos(ang),y+.24*math.sin(ang),z+.7+random.random()*.5));base=Vector((x,y,z+.24));curve(assembly+'_stem'+str(k),[base,(base+end)/2,end],.004,bark)
  for j in range(8):
   t=.3+j*.085;origin=base.lerp(end,t);a=ang+j*2.4;axis=Vector((math.cos(a),math.sin(a),.25));cross=Vector((-math.sin(a),math.cos(a),0));length=.12+random.random()*.08;width=.034;v=[]
   for q in range(9):
    u=q/8;mid=origin+axis*(length*u)+Vector((0,0,.025*math.sin(math.pi*u)));v.extend([tuple(mid-cross*width*math.sin(math.pi*u)),tuple(mid+cross*width*math.sin(math.pi*u))])
   o=mesh(assembly+'_leaf'+str(k)+'_'+str(j),v,[(q*2,q*2+1,q*2+3,q*2+2) for q in range(8)],leaf)
   for p in o.data.polygons:p.use_smooth=True
# Real inset black basin at source sink centre: reversible cuts in copied counter and carcass.
for name in ['V05_N0477_P1_kitchen_tap','V05_N0478_P1_kitchen_tap','V05_N0479_P1_kitchen_tap']:
 o=bpy.data.objects[name]
 for c in list(o.users_collection):c.objects.unlink(o)
cut=box('SINK_CUT',(1.77,2.425,3.49),(2.12,2.99,3.8),dark,0);cut.hide_render=True;cut.hide_set(True);cut.display_type='WIRE'
for name in ['V05_N0464_P1_kitchen_base','V05_N0465_P1_kitchen_base']:
 mod=bpy.data.objects[name].modifiers.new('Sink cavity reversible','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cut
box('SINK_bottom',(1.765,2.42,3.485),(2.125,2.995,3.50),dark,.012)
for lo,hi in [((1.76,2.42,3.49),(1.78,2.995,3.72)),((2.115,2.42,3.49),(2.135,2.995,3.72)),((1.77,2.415,3.49),(2.125,2.435,3.72)),((1.77,2.98,3.49),(2.125,3,3.72))]:box('SINK_side',lo,hi,dark,.005)
curve('pullout_tap',[(1.755,2.59,3.73),(1.755,2.59,3.98),(1.77,2.59,4.045),(1.82,2.59,4.07),(1.93,2.59,4.07),(1.97,2.59,4.03),(1.97,2.59,3.99)],.013,metal)
# Segmented cabinet doors preserve existing carcass and layout.
for i in range(7):
 ya=-.42+i*.62
 box('base_front_'+str(i),(2.332,ya,2.9),(2.354,ya+.61,3.65),mat('A_MDF_hidrofugo_lacado'),.002)
for i in range(466,473):bpy.data.objects['V05_N0'+str(i)+'_P1_kitchen_base'].data.materials[0]=metal
box('backsplash',(1.705,-.42,3.725),(1.72,3.97,4.13),stone,.002)
# Oven/microwave category representation in existing tall unit; precise allocation pending.
for label,z0,z1 in [('oven',3.15,3.72),('microwave',3.85,4.19)]:
 box(label+'_front',(2.84,.09,z0),(3.32,.115,z1),dark,.007)
 curve(label+'_handle',[(2.9,.15,z1-.06),(3.26,.15,z1-.06)],.009,metal)
# Hob burner outlines and downdraft grille, no branded product claim.
for yy in [1.67,2.10]:
 for xx in [3.72,3.91]:
  pts=[(xx+.065*math.cos(t*math.tau/48),yy+.065*math.sin(t*math.tau/48),3.744) for t in range(49)];curve('hob_zone',pts,.001,metal)
for i in range(12):box('downdraft_slot',(3.68+i*.022,1.886,3.752),(3.689+i*.022,1.912,3.755),dark,.001)
# Cushions with piping on L bench. Loose furniture only.
for i in range(4):
 x=5.57+i*.57;o=box('terrace_cushion_'+str(i),(x,-5.10,3.70),(x+.50,-4.94,4.12),linen,.065)
 curve('cushion_seam_'+str(i),[(x+.06,-4.935,3.76),(x+.44,-4.935,3.76),(x+.47,-4.935,4.04),(x+.04,-4.935,4.04),(x+.06,-4.935,3.76)],.002,linen)
# Water absorption and denser physical ripple, preserving transparent transmission.
m=mat('B_Agua');nt=m.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL');absorb=nt.nodes.new('ShaderNodeVolumeAbsorption');absorb.inputs['Color'].default_value=(.25,.75,.66,1);absorb.inputs['Density'].default_value=.32;nt.links.new(absorb.outputs[0],out.inputs['Volume'])
for n in nt.nodes:
 if n.type=='TEX_NOISE':n.inputs['Scale'].default_value=3
# Fine grain layered over metre-scale plank colors.
for name in ['A_Riga_estratificada','A_Riga_deck']:
 m=mat(name);nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');brick=next(n for n in nt.nodes if n.type=='TEX_BRICK');ramp=next(n for n in nt.nodes if n.type=='VALTORGB');mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.35;nt.links.new(brick.outputs['Color'],mix.inputs[1]);nt.links.new(ramp.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs[0],p.inputs['Base Color'])
# Exposure and supplemental soft fill for readable material evaluation; not an installed luminaire claim.
s.view_settings.exposure=.85
for name,pos,target,power,size in [('kitchen_fill',(4.2,2,5.25),(2,1.6,3.6),180,3),('living_fill',(7,1,5.3),(6,0,3.4),220,4)]:
 d=bpy.data.lights.new('V05_STUDIO_'+name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o['status']='studio_fill_only_not_construction_spec'
# Save library with all v05 materials and actual node values.
mats=[m for m in bpy.data.materials if m.name.startswith('V05_')]
for m in mats:
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');m['pbr_parameters']=json.dumps({k:list(p.inputs[k].default_value) if k=='Base Color' else p.inputs[k].default_value for k in ['Base Color','Roughness','Metallic','IOR','Transmission Weight']});m.asset_mark()
bpy.data.libraries.write(str(OUT/'Casa_Palma_Materials_v05.blend'),set(mats),fake_user=True)
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('v05 detail pass saved; appliance positions remain proposals, exact specification pending')
