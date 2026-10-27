"""Thirty camera survey of the unchanged v27 master."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v28';O.mkdir(exist_ok=True)
selection={8:['hall-a','hall-b'],17:['suite-wide','suite-furniture','suite-detail'],18:['children-wide','children-bed','children-play'],27:['wc-master-a','wc-master-b','wc-child-a','wc-child-b','wc-social-a','wc-social-b'],19:['living-kitchen','living','kitchen','dining','decor'],20:['office-wide','office-detail','office-decor'],21:['terrace-overview','outdoor-kitchen','grill-detail'],23:['lounge-planter','pool-connection','glass-side'],26:['chaise-detail','pool-overview']}
views=[]
for version,ids in selection.items():
 source=json.loads((R/f'model/visual-v{version:02}/views.json').read_text(encoding='utf-8-sig'))
 for id in ids:
  v=next(dict(v) for v in source if v['id']==id);v['status']='current_master_survey_preview';v['source_camera_version']=version;views.append(v)
assert len(views)==30 and len({v['id'] for v in views})==30
(O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8')
render=(R/'scripts/blender_render_v27.py').read_text(encoding='utf-8-sig').replace('visual-v27','visual-v28')
render=render.replace("for v in views:\n", "for v in views:\n if any(r['id']==v['id'] and (ROOT/r['file']).exists() for r in records):continue\n")
(R/'scripts/blender_render_v28.py').write_text(render,encoding='utf-8')
print('Prepared 30 views, v27 geometry unchanged')

