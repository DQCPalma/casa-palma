"""Match office windows to sideboard windows, retain CAD widths and stair exception."""
import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v16';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v16.blend';assert not target.exists();assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v15.blend'
col=bpy.data.collections['V08_P1'];old=3.15;new=3.87;head=4.75;report=[]
for o in col.all_objects:
 if o.type!='MESH' or o.get('opening_id') not in ('P1_V09','P1_V11'):continue
 for v in o.data.vertices:
  p=o.matrix_world@v.co
  if 'spandrel' in o.name:
   if p.z>3:p.z+=new-old
  elif 'lintel' in o.name or 'cassette' in o.name:pass
  elif 'sill' in o.name:p.z+=new-old
  else:p.z=new+(p.z-old)*(head-new)/(head-old)
  v.co=o.matrix_world.inverted()@p
 o['sill_above_floor']=1.07;o['head_above_floor']=1.95;o['status']='client office windows match sideboard window height and sill; CAD width retained'
for oid in ('P1_V09','P1_V11'):
 ps=[o.matrix_world@v.co for o in col.all_objects if o.get('opening_id')==oid and 'jamb' in o.name for v in o.data.vertices];lo=min(p.z for p in ps);hi=max(p.z for p in ps);assert abs(lo-new)<1e-5 and abs(hi-head)<1e-5
 report.append(dict(id=oid,sill=lo-2.8,height=hi-lo,head=hi-2.8,width=max(p.x for p in ps)-min(p.x for p in ps)))
(O/'geometry.json').write_text(json.dumps(report,indent=2))
views=json.loads((R/'model/visual-v15/views.json').read_text());views=[v for v in views if v['id'] in ('office-a','living-a')];(O/'views.json').write_text(json.dumps(views,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);print(json.dumps(report))
