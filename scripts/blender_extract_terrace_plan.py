import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/terrace-plan';O.mkdir(exist_ok=True)
s=bpy.data.scenes['CP_V08_P1'];bpy.context.window.scene=s;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();items=[]
for o in s.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 p=[o.matrix_world@Vector(v) for v in o.bound_box];lo=[min(v[i] for v in p) for i in range(3)];hi=[max(v[i] for v in p) for i in range(3)]
 if not (lo[1]<-2.3 and hi[1]>-8.5 and lo[0]>1.2 and hi[0]<8.2 and lo[2]>2.9) and not o.name.startswith(('V08_TERRACE_STEP','V34_terrace_stone_connection')):continue
 n=o.name.lower();detail=any(k in n for k in ['leaf','stem','flower','foliage','tile','piping','welt','fastener','wick','flame','slat','bottle','seam'])
 d=dict(name=o.name,lo=lo,hi=hi,detail=detail,collections=[c.name for c in o.users_collection])
 if not detail:
  ev=o.evaluated_get(dg);me=ev.to_mesh();verts=[list(ev.matrix_world@v.co) for v in me.vertices];d['points']=verts
  if 'envelope' in n:d['faces']=[[verts[i][:2] for i in f.vertices] for f in me.polygons if len(f.vertices)>2]
  ev.to_mesh_clear()
 items.append(d)
(O/'inventory.json').write_text(json.dumps(dict(master=bpy.data.filepath,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),units=s.unit_settings.scale_length,objects=items)),encoding='utf-8')
print('Extracted',len(items),'objects')
