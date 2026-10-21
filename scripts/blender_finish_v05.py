"""Final pilot setup and provisional terrace guards; all new details reversible."""
import bpy,bmesh,json,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/interiors-v05'
if bpy.data.objects.get('V05_GUARD_panel_0'):raise RuntimeError('Guard study already exists')
p=json.loads((R/'model/architecture-v04/parameters.json').read_text());reg=p['registration']['P1'];c=json.loads((R/'model/production/revision-02/components.json').read_text())['components'];t=next(x for x in c if x['kind']=='terrace');pts=[(x+reg[0],y+reg[1]) for x,y in t['outline']]
col=bpy.data.collections['V05_P1'];glass=bpy.data.materials['V05_A_Vidro_duplo'].copy();glass.name='V05_B_Guarda_vidro_estudo';glass['category']='B';glass['source']='Estudo guarda terraco CAD; nao pormenor estrutural';glass['status']='pending_validation_laminated_safety_glass_thickness_and_fixings';glass['application']='Guarda exterior; espessura .012m provisoria'
for i,(a,b) in enumerate(zip(pts,pts[1:])):
 if abs(a[1]-b[1])<1e-5 and a[1]>-2.6:continue
 dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy);nx,ny=-dy/length*.006,dx/length*.006;z0,z1=3.22,4.26
 v=[(a[0]+nx,a[1]+ny,z0),(b[0]+nx,b[1]+ny,z0),(b[0]-nx,b[1]-ny,z0),(a[0]-nx,a[1]-ny,z0),(a[0]+nx,a[1]+ny,z1),(b[0]+nx,b[1]+ny,z1),(b[0]-nx,b[1]-ny,z1),(a[0]-nx,a[1]-ny,z1)]
 me=bpy.data.meshes.new('V05_GUARD');me.from_pydata(v,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.materials.append(glass);o=bpy.data.objects.new('V05_GUARD_panel_'+str(i),me);col.objects.link(o);o['status']='provisional_guard_not_certified';o['source']='CAD terrace perimeter envelope';o['height_above_deck_m']=1.1
# Recalculate outward normals: the CAD perimeter orientation reverses prism winding.
for o in col.all_objects:
 if o.name.startswith('V05_GUARD'):
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
# Old web guard panels are retained only in originals, avoiding doubled glass.
for o in list(col.all_objects):
 if o.name.startswith('V05_N') and 'guard' in o.get('assembly','') and 'terrace' in o.get('assembly',''):
  for cc in list(o.users_collection):cc.objects.unlink(o)
s=bpy.data.scenes['CP_V05_CYCLES_PILOT'];s.view_settings.exposure=.4
bpy.data.lights['V05_STUDIO_kitchen_fill'].energy=90;bpy.data.lights['V05_STUDIO_living_fill'].energy=110
# Make all material metadata independently readable, including exact current PBR values.
rows=[];mats=[m for m in bpy.data.materials if m.name.startswith('V05_')]
for m in mats:
 q=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');params={k:list(q.inputs[k].default_value) if k=='Base Color' else q.inputs[k].default_value for k in ['Base Color','Roughness','Metallic','IOR','Transmission Weight']};m['pbr_parameters']=json.dumps(params);m.asset_mark();rows.append({'name':m.name,'metadata':{k:m[k] for k in m.keys()},'pbr':params})
(O/'material-library.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8',newline='\n');bpy.data.libraries.write(str(O/'Casa_Palma_Materials_v05.blend'),set(mats),fake_user=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('Guard perimeter study and balanced pilot illumination saved')
