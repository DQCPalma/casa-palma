"""Use installed official Poliigon addon. Free assets only; never spend credits.
Run once to queue downloads, then again after completion to import materials.
Textures remain in the user's licensed local library, outside Git.
"""
import bpy,sys
T=sys.modules['poliigon-addon-blender.toolbox'].cTB
for aid in (7827,7760,7442):
 a=T._asset_index.all_assets[aid]
 if a.is_local:
  print(bpy.ops.poliigon.poliigon_material(asset_id=aid,size='4K',do_apply=False,reuse_material=True))
 else:
  assert a.credits==0,'Refusing non-free asset acquisition'
  job=T.api_rc.create_job_download_asset(a,size='4K')
  T.api_rc.add_job_purchase_asset(a,job_download=job)
  print('Queued free Poliigon asset',aid,a.asset_name)
