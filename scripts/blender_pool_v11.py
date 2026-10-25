"""Client chooses fitted rear seat pads, retaining the 40cm platform."""
import bpy,bmesh,ast,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v11';O.mkdir(exist_ok=True)
target=R/'model/blender/Casa_Palma_Master_v11.blend'
assert not target.exists()
assert Path(bpy.data.filepath).name=='Casa_Palma_Master_v10.blend'
added=[];col=bpy.data.collections['V10_POOL_CLIENT_LAYOUT']
source=(R/'scripts/blender_build_v07.py').read_text().replace("'V07_'","'V11_'")
source=source.replace('wrinkles=.012*','wrinkles=.002*').replace('+.008*math.sin(v*43)','+.0015*math.sin(v*43)')
tree=ast.parse(source);exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('mesh','curve','cushion')],type_ignores=[]),'<authored upholstery>','exec'))
linen=bpy.data.materials['V08_V05_C_Linho_areia'];sage=bpy.data.materials['V08_C_sage_textile']
# Mirrored world placement: rear seating spans the water side, clear of lateral chaise.
B=-7.93381;top=4.03;records=[]
for i in range(3):
 x=2.89319+i*.76
 o=cushion('POOL_rear_seat_'+str(i+1),(x,B+.22,top+.003),(x+.72,B+.58,top+.113),linen if i!=1 else sage)
 o['status']='client-approved placement; custom outdoor upholstery proposal';o['platform_depth_m']=.40
 ps=[o.matrix_world@v.co for v in o.data.vertices];lo=[min(v[k] for v in ps) for k in range(3)];hi=[max(v[k] for v in ps) for k in range(3)]
 assert lo[1]>=B+.20 and hi[1]<=B+.60
 records.append(dict(object=o.name,bounds=[lo,hi],nominal_size=[.72,.36,.11]))
s=bpy.data.scenes['CP_V10_POOL_REVIEW'];s.name='CP_V11_POOL_REVIEW'
views=json.loads((R/'model/visual-v10/views.json').read_text())
for v in views:v['scene']=s.name
(O/'views.json').write_text(json.dumps(views,indent=2))
(O/'geometry.json').write_text(json.dumps(dict(rear_platform_depth=.40,rear_chaise_cancelled=True,right_chaise_retained=True,pool_geometry_unchanged=True,seat_pads=records,fit_verified=True),indent=2))
bpy.context.window.scene=s;s.camera=bpy.data.objects['V09_CAM_pool-front']
bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
print('Three fitted rear pads saved; 40cm platform preserved; right chaise unchanged')
