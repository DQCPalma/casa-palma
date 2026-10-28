import bpy,ast,bmesh,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];added=[];col=bpy.data.collections['V32_GLASS_L_TV']
t=ast.parse((R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V32_'"));exec(compile(ast.Module(body=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','box')],type_ignores=[]),'<helpers>','exec'))
wood=bpy.data.objects['V19_chair_seat_wood'].data.materials[0]
for o in list(bpy.context.scene.objects):
 if o.name.startswith(('V19_chair_leg','V19_chair_backpost')):
  for c in list(o.users_collection):c.objects.unlink(o)
  bpy.data.collections['V32_ARCHIVED'].objects.link(o)
for x,y,axis,sign in [(4.76,.92,0,-1),(4.76,1.82,0,-1),(5.92,.92,0,1),(5.92,1.82,0,1),(5.34,2.47,1,1),(5.34,.26,1,-1)]:
 for dx in [-.17,.17]:
  for dy in [-.17,.17]:box('chair_leg_corrected',(x+dx-.018,y+dy-.018,2.8),(x+dx+.018,y+dy+.018,3.23),wood,.005)
 for v in [-.17,.17]:
  cx=x+(sign*.255 if axis==0 else v);cy=y+(sign*.255 if axis==1 else v)
  box('chair_back_support',(cx-.016,cy-.016,3.20),(cx+.016,cy+.016,3.55),wood,.004)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v32.blend'),compress=True)
