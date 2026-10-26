"""Visual QA refinements after the first native preview."""
import bpy,bmesh,ast,math,random,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v17';col=bpy.data.collections['V17_SUITE_REFERENCE'];added=[]
src=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V17_'")
tree=ast.parse(src);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mat','mesh','box','curve','lathe','bounds')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.materials['Poliigon_WoodVeneerOak_7760_4K'];ivory=bpy.data.materials['V17_ivory_cotton'];plaster=bpy.data.materials['V17_art_plaster']
ceramic=mat('warm_ceramic',(.39,.30,.20),.44)
for cy in (.55,2.72):
 lathe('lamp_ceramic',(1.95,cy,.52),[(0,0),(.07,0),(.084,.025),(.08,.10),(.049,.14),(.03,.15),(0,.15)],ceramic)
# Natural creasing and weight replace the flat floating throw.
o=bpy.data.objects['V17_blanket']
for v in o.data.vertices:
 x,y,z=v.co;edge=max(0,(.88-y)/.19,(y-2.44)/.19);v.co.z=.585-.36*edge+.005*math.sin(x*65+y*7)+.003*math.cos(y*57+x*4)
o.modifiers.new('Woven blanket thickness','SOLIDIFY').thickness=.003
# Textile on throw and pillows from the free licensed Poliigon chenille.
base=bpy.data.materials.get('FabricPlainGreyChenille019_4K')
if base:
 dyed=base.copy();dyed.name='V17_Poliigon_chenille_taupe';n=dyed.node_tree.nodes;l=dyed.node_tree.links;p=next(q for q in n if q.type=='BSDF_PRINCIPLED');old=p.inputs['Base Color'].links[0].from_socket
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.48,.35,.23,1);l.new(old,mix.inputs[1]);l.new(mix.outputs[0],p.inputs['Base Color'])
 for q in col.objects:
  if any(k in q.name for k in ('blanket','taupe_pillow','lumbar_pillow')):q.data.materials.clear();q.data.materials.append(dyed)
# Thin irregular relief mesh supplies actual plaster grain and abstract broad arcs.
o=bpy.data.objects['V17_art_plaster'];me=o.data
for q in list(col.objects):
 if q.name.startswith('V17_art_relief'):
  col.objects.unlink(q);bpy.data.collections['V17_REPLACED_SUITE'].objects.link(q)
vs=[];fs=[];random.seed(17);ny=140;nz=80
for i in range(ny+1):
 for j in range(nz+1):
  y=.952+1.416*i/ny;z=1.492+.796*j/nz;vs.append((1.715+random.uniform(-.0018,.0018),y,z))
for i in range(ny):
 for j in range(nz):a=i*(nz+1)+j;fs.append((a,a+1,a+nz+2,a+nz+1))
mesh('art_relief_surface',vs,fs,plaster)
for k in range(4):
 pts=[]
 for i in range(100):
  y=.96+1.40*i/99;z=1.57+.14*k+.13*math.sin(i/99*2.5+k)
  pts.append((1.718,y,z))
 curve('art_abstract_arc',pts,.0011,plaster)
# Add small ceramics on the dresser, rather than photo cutouts.
lathe('dresser_vase',(4.84,1.61,.79),[(0,0),(.07,0),(.09,.10),(.055,.20),(.025,.24),(.021,.24),(.02,.21)],ceramic)
for k in range(4):
 curve('vase_branch',[(4.84,1.61,.99),(4.84+.02*k,1.61+.015*k,1.16),(4.79+.025*k,1.64+.02*k,1.29)],.002,wood)
 for j in range(5):
  z=1.07+j*.035;x=4.84+.01*k;y=1.61+.012*k
  mesh('vase_leaf',[(x,y,z),(x+.045,y+.018,z+.018),(x+.065,y+.025,z+.032),(x+.02,y+.015,z+.022)],[(0,1,2,3)],mat('leaf_'+str(k)+'_'+str(j),(.075,.10,.035),.65))
for j in range(2):box('dresser_book',(4.73,.56,.79+j*.025),(4.96,.88,.812+j*.025),ivory,.001)
# Warmer directional daylight, kept separate from built lighting.
s=bpy.data.scenes['CP_V08_P0'];d=bpy.data.lights.new('V17_sun','SUN');d.energy=1.25;d.angle=.08;d.color=(1,.86,.67);o=bpy.data.objects.new('V17_sun',d);s.collection.objects.link(o);o.rotation_euler=(Vector((-1,-2,-2))).to_track_quat('-Z','Y').to_euler()
views=json.loads((O/'views.json').read_text())
for ident,loc,aim,lens in [('suite-wide',(4.58,.25,1.58),(2.8,1.77,1.03),19),('suite-furniture',(2.35,.32,1.55),(4.50,1.90,.68),22),('suite-detail',(3.12,2.76,1.50),(1.86,1.65,.84),35)]:
 d=bpy.data.cameras.new('V17_CAM_'+ident);o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;views.append(dict(id=ident,room='Suite principal',scene=s.name,camera=o.name,floor='P0'))
(O/'views.json').write_text(json.dumps(views,indent=2));bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Refined lamps, textile, drape, relief art and cameras')
