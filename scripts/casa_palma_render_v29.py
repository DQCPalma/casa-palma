"""Casa Palma v29 — 30 genuine Blender Cycles material-and-lighting studies.
Never edits the original master or changes room geometry/camera transforms.
Intentionally uses original embedded Poliigon/PBR node materials if available.
"""
import bpy,json,hashlib,time,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"model"/"visual-v29-nyc";OUT.mkdir(parents=True,exist_ok=True)
views=json.loads((ROOT/"model/visual-v28/views.json").read_text(encoding="utf-8-sig"))
if len(views)!=30:raise RuntimeError("Expected exactly thirty V28 camera definitions")
if Path(bpy.data.filepath).name!="Casa_Palma_Master_v27.blend":
 raise RuntimeError("Wrong source master: "+bpy.data.filepath)
# Use original v27 material nodes and high-quality shading. We do not substitute
# flat RGB swatches for photorealistic Poliiigon image-based surfaces.
pbr=[m.name for m in bpy.data.materials if m.use_nodes and any(n.type=="TEX_IMAGE" for n in m.node_tree.nodes)]
for obj in bpy.data.objects:
 if obj.type=="MESH":
  try:obj.data.use_auto_smooth=True
  except Exception: pass
# Photographic Cycles settings; lighting/material nodes retained from original.
records=[]
for i,v in enumerate(views,1):
 shot=v["id"];s=bpy.data.scenes.get(v["scene"]);cam=bpy.data.objects.get(v["camera"])
 if not s or not cam:
  records.append({"id":shot,"status":"missing_camera_or_scene","scene":v["scene"],"camera":v["camera"]})
  continue
 s.camera=cam;s.render.engine="CYCLES";s.cycles.device="CPU"
 s.cycles.samples=int(os.getenv("CP_SAMPLES","80"));s.cycles.use_denoising=True
 s.render.resolution_x=int(os.getenv("CP_WIDTH","1920"));s.render.resolution_y=int(os.getenv("CP_HEIGHT","1080"))
 s.render.resolution_percentage=100
 try:
  s.view_settings.view_transform="AgX"
  s.view_settings.look="AgX - Medium High Contrast"
 except Exception:pass
 s.render.image_settings.file_format="JPEG";s.render.image_settings.quality=97
 s.render.film_transparent=False
 fname=f"{i:02d}-{shot}.jpg";path=OUT/fname;s.render.filepath=str(path)
 print("CASA_PALMA_V29_RENDER_BEGIN",i,shot,flush=True);t=time.monotonic()
 try:
  bpy.ops.render.render(write_still=True,scene=s.name)
  records.append({"id":shot,"room":v["room"],"scene":s.name,"camera":cam.name,
      "source":"Casa_Palma_Master_v27.blend plus original visual-v28 camera",
      "file":fname,"resolution":[s.render.resolution_x,s.render.resolution_y],
      "samples":s.cycles.samples,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
      "status":"rendered_material_and_lighting_study_not_final",
      "seconds":round(time.monotonic()-t,1)})
  print("CASA_PALMA_V29_RENDER_DONE",i,shot,flush=True)
 except Exception as e:
  records.append({"id":shot,"status":"failed","error":str(e)})
 (OUT/"manifest.json").write_text(json.dumps({
  "source_master":"model/blender/Casa_Palma_Master_v27.blend",
  "reference_gallery":"model/visual-v28/",
  "geometry_modified":False,
  "cameras_modified":False,
  "pbr_materials_found":len(pbr),
  "material_strategy":"preserve authentic original embedded PBR; enhance rendering and photographic color management",
  "limitations":"This is the faithful-photography baseline, not a furnished no-budget luxury redesign; image-dependent missing PBR textures remain missing and cannot be fabricated.",
  "views":records},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("COMPLETED",sum(x["status"].startswith("rendered") for x in records),"/30",flush=True)
