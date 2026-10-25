"""Match all opposite-facade windows to kitchen vertical dimensions; retain CAD widths."""
import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v14';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v14.blend';assert not target.exists();assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v13.blend'
col=bpy.data.collections['V08_P1'];bar=bpy.data.objects['V08_N0503_P1_breakfast'];z=max((bar.matrix_world@v.co).z for v in bar.data.vertices);head=4.75;old=4.15
for o in col.all_objects:
 if o.type!='MESH' or o.get('opening_id') not in ('P1_V12','P1_V13','P1_V07','P1_V10'):continue
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if 'spandrel' in o.name:
   if p.z>3:p.z+=z-old
  elif 'lintel' in o.name or 'cassette' in o.name:pass
  elif 'sill' in o.name:p.z+=z-old
  else:p.z=z+(p.z-old)*(head-z)/(head-old)
  v.co=o.matrix_world.inverted()@p
 o['sill_above_floor']=z-2.8;o['head_above_floor']=head-2.8;o['status']='client all opposite facade windows match kitchen height and sill; CAD widths retained'
report=[]
for oid,width in [('P1_V06',2.166),('P1_V12',1.77),('P1_V13',1.77),('P1_V07',1.565),('P1_V10',1)]:
 vs=[o.matrix_world@v.co for o in col.all_objects if o.get('opening_id')==oid and ('jamb' in o.name or 'rail' in o.name) for v in o.data.vertices]
 lo=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)]
 assert abs(lo[2]-z)<1e-5 and abs(hi[2]-head)<1e-5 and abs(hi[0]-lo[0]-width)<1e-5
 report.append(dict(id=oid,sill=lo[2]-2.8,head=hi[2]-2.8,height=hi[2]-lo[2],width=hi[0]-lo[0]))
s=bpy.data.scenes['CP_V08_P1'];d=bpy.data.cameras.new('V14_CAM_facade');c=bpy.data.objects.new(d.name,d);s.collection.objects.link(c);c.location=(6.34,12,4.2);c.rotation_euler=(Vector((6.34,3.89,3.85))-c.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=10.8
views=[dict(id='facade-windows',room='Fachada oposta ao terraco',floor='Piso1',scene=s.name,camera=c.name,status='preview')]
views+= [v for v in json.loads((R/'model/visual-v13/views.json').read_text()) if v['id']=='kitchen-a']
(O/'views.json').write_text(json.dumps(views,indent=2));(O/'geometry.json').write_text(json.dumps(dict(windows=report,all_passed=True,widths_retained=True),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print(json.dumps(report))
