"""Resumable native Cycles render; select VIEW_IDS and optional FINAL in caller globals."""
import bpy,json,time,hashlib
from pathlib import Path
from mathutils import Vector
if 'V35_CAM_dining-4' not in bpy.data.objects:
 o=bpy.data.objects['V32_CAM_dining-4'];n=o.copy();n.data=o.data.copy();n.name='V35_CAM_dining-4';bpy.data.scenes['CP_V08_P1'].collection.objects.link(n);n.location=(4.65,0.35,4.3);n.rotation_euler=(Vector((5.6,1.9,3.6))-n.location).to_track_quat('-Z','Y').to_euler();n.data.lens=24

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'model/visual-v35';views=json.loads((OUT/'views.json').read_text(encoding='utf-8-sig'));prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
final=globals().get('FINAL',False);ids=globals().get('VIEW_IDS',[v['id'] for v in views]);dest=OUT/('4k' if final else 'previews');dest.mkdir(exist_ok=True);originals=OUT/'originals';originals.mkdir(exist_ok=True);records=[]
log=OUT/'render-log.json'
if log.exists():records=json.loads(log.read_text(encoding='utf-8-sig'))
for v in views:
 if v['id'] not in ids:continue
 s=bpy.data.scenes[v['scene']];s.camera=bpy.data.objects[v['camera']];s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=256 if final else 64;s.cycles.use_denoising=True;s.render.resolution_x=3840 if final else 1920;s.render.resolution_y=2160 if final else 1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG' if final else 'JPEG';s.render.image_settings.quality=95;s.render.filepath=str((originals if final else dest)/(v['id']+('.png' if final else '.jpg')));t=time.time();bpy.ops.render.render(write_still=True,scene=s.name)
 if final:s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;bpy.data.images['Render Result'].save_render(str(dest/(v['id']+'.jpg')),scene=s)
 path=dest/(v['id']+'.jpg');records=[r for r in records if not(r['id']==v['id'] and r['resolution'][0]==s.render.resolution_x)];records.append({'id':v['id'],'room':v['room'],'scene':s.name,'camera':v['camera'],'resolution':[s.render.resolution_x,s.render.resolution_y],'samples':s.cycles.samples,'engine':'CYCLES','device':'OPTIX','seconds':round(time.time()-t,2),'file':str(path.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'status':'4K study - not approved final' if final else 'preview','original_png':str((originals/(v['id']+'.png')).relative_to(ROOT)).replace('\\','/') if final else None});log.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8-sig',newline='\n');print(v['id'],'done',round(time.time()-t,1),'s')
print('Render batch completed')



















