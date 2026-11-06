import bpy,json,time,hashlib
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v35';s=bpy.data.scenes['CP_V08_P1']
shots=[
('terrace-5','Sofá em L com piscina ao fundo',(7.65,-2.85,4.65),(4.9,-5.6,3.85),22),
('terrace-6','Da piscina para a sala',(2.8,-7.5,4.85),(6.1,-2.8,3.95),22),
('terrace-7','Piscina e patamar de perto',(4.8,-4.1,4.65),(3.55,-6.65,3.9),28),
('terrace-8','Lounge e iluminação',(5.65,-3.0,4.35),(7.1,-4.35,3.65),26),
('terrace-9','Bancada e ligação à sala',(5.4,-5.1,4.65),(4.3,-2.7,4.0),26)]
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
views=json.loads((O/'views.json').read_text(encoding='utf-8-sig'));records=json.loads((O/'render-log.json').read_text(encoding='utf-8-sig'))
for ident,title,loc,target,lens in shots:
 name='V35_CAM_'+ident;o=bpy.data.objects.get(name)
 if not o:o=bpy.data.objects.new(name,bpy.data.cameras.new(name));s.collection.objects.link(o)
 o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_start=.03
 if ident not in globals().get('VIEW_IDS',[x[0] for x in shots]):continue
 s.camera=o;s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=96;s.cycles.use_denoising=True;s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
 p=O/'previews'/f'{ident}.jpg';s.render.filepath=str(p);t=time.time();bpy.ops.render.render(write_still=True,scene=s.name)
 views=[v for v in views if v['id']!=ident]+[dict(id=ident,room='Terraço',floor='T',scene=s.name,camera=name,title=title)]
 records=[v for v in records if v['id']!=ident]+[dict(id=ident,room='Terraço',scene=s.name,camera=name,resolution=[1920,1080],samples=96,engine='CYCLES',device='OPTIX',seconds=round(time.time()-t,2),file=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),status='preview')]
 (O/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=2),encoding='utf-8');(O/'render-log.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
 print(ident,'done')
bpy.data.libraries.write(str(O/'terrace-cameras.blend'),{bpy.data.objects['V35_CAM_'+x[0]] for x in shots})
