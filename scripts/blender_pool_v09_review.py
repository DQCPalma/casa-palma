"""Visual QA: orient client right in frontal view; isolate pool for legibility."""
import bpy,json,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v09'
c=bpy.data.collections['V09_POOL_CLIENT_LAYOUT'];center=1.60319+3.88/2
assert not c.get('orientation_reviewed')
for o in c.all_objects:
 # Reflection in world X, preserving world-baked meshes and fittings alike.
 from mathutils import Matrix
 o.matrix_world=Matrix.Translation((2*center,0,0))@Matrix.Diagonal((-1,1,1,1))@o.matrix_world
c['orientation_reviewed']=True;c['right_definition']='right when looking at front glass, from positive world Y'
s=bpy.data.scenes.new('CP_V09_POOL_REVIEW');s.collection.children.link(c);s.world=bpy.data.scenes['CP_V08_TERRACE_DUSK'].world
for name in ('V09_CAM_pool-front','V09_CAM_pool-top','V09_CAM_pool-detail','V08_pool_sun'):s.collection.objects.link(bpy.data.objects[name])
s.view_settings.view_transform=bpy.data.scenes['CP_V08_TERRACE_DUSK'].view_settings.view_transform
bpy.data.objects['V09_CAM_pool-top'].rotation_euler=(0,0,math.pi);bpy.data.objects['V09_CAM_pool-top'].data.ortho_scale=5.5
# Neutral review ground is separate from production geometry.
me=bpy.data.meshes.new('Review ground');me.from_pydata([(-20,-20,3.155),(20,-20,3.155),(20,20,3.155),(-20,20,3.155)],[],[(0,1,2,3)]);ob=bpy.data.objects.new('V09_REVIEW_GROUND_NOT_ARCHITECTURE',me);s.collection.objects.link(ob)
me.materials.append(bpy.data.materials['V08_V05_B_Porcelanico_limestone_areia'])
for o in c.all_objects:
 if 'leaf' in o.name:
  m=o.modifiers.new('Leaf lamina','SOLIDIFY');m.thickness=.0005
views=json.loads((O/'views.json').read_text())
for v in views:
 if v['id'].startswith('pool-'):v['scene']=s.name;v['limitations']=['isolated assembly review; neutral ground is not architecture']
(O/'views.json').write_text(json.dumps(views,indent=2))
bpy.context.window.scene=s;s.camera=bpy.data.objects['V09_CAM_pool-front']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
print('Right-hand bench corrected; dedicated pool review scene saved')
