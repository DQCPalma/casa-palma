import bpy,json
from pathlib import Path
from mathutils import Matrix,Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v33'
bpy.context.window.scene=bpy.data.scenes['CP_V08_P0'];bpy.context.view_layer.update()
for name in ['V27_walkin_glass','V27_screen_channel']:
 o=bpy.data.objects[name];o.matrix_world=Matrix.Translation((0,-2.806,0))@Matrix.Diagonal((1,-1,1,1))@o.matrix_world
 o['v33_change']='WC principal: entrada invertida a pedido do utilizador'
views=json.loads((O/'views.json').read_text(encoding='utf-8-sig'))
for suffix in ['a','b']:views.append(dict(id='wc-master-'+suffix,room='WC principal — duche invertido',floor='P0',scene='CP_V08_P0',camera='V08_CAM_wc-master-'+suffix))
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8')
v=json.loads((O/'verification.json').read_text());v['shower']='WC principal: glass and channel reflected in tray Y midpoint -1.403m';(O/'verification.json').write_text(json.dumps(v,indent=2),encoding='utf-8')
o=bpy.data.objects['V33_CAM_terrace'];o.location=(5.6,-2.6,4.15);o.rotation_euler=(Vector((5.64,-4.93,3.45))-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=30
bpy.ops.wm.save_as_mainfile(filepath=str(R/'model/blender/Casa_Palma_Master_v33.blend'),compress=True)
