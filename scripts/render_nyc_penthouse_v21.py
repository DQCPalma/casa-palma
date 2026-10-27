"""25-shot non-destructive NYC penthouse material-study from Casa_Palma_Master_v21.blend.
Preserves scene geometry, existing camera transforms and all original masters.
"""
import bpy, json, hashlib, sys, time, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"model"/"penthouse-nyc-v21"
OUT.mkdir(parents=True,exist_ok=True)
views={v["id"]:v for v in json.loads((ROOT/"model/visual-v08/views.json").read_text())}
terrace={v["id"]:v for v in json.loads((ROOT/"model/visual-v21/views.json").read_text())}
ids=["hall-a","hall-b","suite-a","suite-b","suite-detail","children-a","children-b","wc-master-a","wc-master-b","wc-child-a","wc-child-b","living-a","living-b","living-detail","wide-a","wide-b","kitchen-a","kitchen-b","dining-a","dining-b","office-a","office-b","wc-social-a","wc-social-b","terrace-overview"]
assert Path(bpy.data.filepath).name=="Casa_Palma_Master_v21.blend"
def rgba(c): return tuple(c)+(1.,)
def nice(name,color,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=rgba(color);m.use_nodes=True;p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=rgba(color);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough;return m
ivory=nice("NYC23_ivory_travertine",(.67,.58,.45),.03,.24)
bronze=nice("NYC23_warm_bronze",(.31,.20,.11),.78,.21)
walnut=nice("NYC23_smoked_walnut",(.15,.085,.049),.05,.31)
fabric=nice("NYC23_cashmere_taupe",(.53,.43,.33),0,.84)
offwhite=nice("NYC23_silk_boucle_cream",(.82,.74,.64),0,.87)
black=nice("NYC23_dark_bronze",(.048,.037,.034),.62,.26)
matmap=[(("stone","limestone","travertine","porcelain","neolith","marble","ceramic"),ivory),
(("wood","oak","veneer","riga","timber","walnut","carvalho"),walnut),
(("metal","brass","bronze","chrome","copper"),bronze),
(("fabric","sofa","chenille","boucle","cushion","curtain","linen","textile"),fabric)]
# Non-destructive material remap of objects ONLY in interior/decor collections.
# Avoid CAD geometry, glass, pool water, planting, light emission and architecture.
protected=("glass","water","pool","leaf","soil","plant","grass","led","emission","cad","window","door","wall","floor","roof","stair")
changed=0
for obj in bpy.data.objects:
 if obj.type!="MESH":continue
 on=obj.name.lower()
 if any(t in on for t in ("cad_","wall","window","door","roof","stair","pool","glaz")):continue
 for i,old in enumerate(obj.data.materials):
  if old is None:continue
  mn=old.name.lower()
  if any(t in mn for t in protected):continue
  if "chair" in on or "armchair" in on or "sofa" in on or "headboard" in on: new=offwhite
  else:
   new=next((m for names,m in matmap if any(n in mn for n in names)),None)
  if new and old!=new:
   obj.data.materials[i]=new;changed+=1
# World and color-management treatment: high-end photographic, not construction specification.
for scene in bpy.data.scenes:
 try:
  scene.view_settings.view_transform="AgX"
  scene.view_settings.look="AgX - Medium High Contrast"
 except:pass
records=[]
for idx,shot in enumerate(ids,1):
 v=views.get(shot) or terrace.get(shot)
 if not v: records.append({"shot":shot,"status":"view_absent"});continue
 scene=bpy.data.scenes.get(v["scene"]);cam=bpy.data.objects.get(v["camera"])
 if scene is None or cam is None:
  records.append({"shot":shot,"status":"scene_or_camera_missing","scene":v["scene"],"camera":v["camera"]});continue
 scene.camera=cam;scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=40
 scene.cycles.use_denoising=True;scene.render.resolution_x=1440;scene.render.resolution_y=810;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format="JPEG";scene.render.image_settings.quality=94
 path=OUT/(f"{idx:02d}_{shot}.jpg");scene.render.filepath=str(path)
 print("NYC_RENDER_START",idx,shot,flush=True)
 ts=time.time()
 try:
  bpy.ops.render.render(write_still=True,scene=scene.name)
  records.append({"shot":shot,"room":v["room"],"source_master":"Casa_Palma_Master_v21.blend","scene":scene.name,"camera":cam.name,"file":path.name,"resolution":[1440,810],"samples":40,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"seconds":round(time.time()-ts,1),"status":"material_study_not_final"})
  print("NYC_RENDER_OK",idx,shot,round(time.time()-ts,1),flush=True)
 except Exception as e:
  records.append({"shot":shot,"status":"render_error","error":str(e)})
 (OUT/"manifest.json").write_text(json.dumps({"concept":"NYC no-budget penthouse; material study based on unchanged V21 geometry, not full refurnishing","source":"Casa_Palma_Master_v21.blend","material_slots_replaced":changed,"views":records},ensure_ascii=False,indent=2))
print("NYC_RENDER_TOTAL",len([r for r in records if r["status"]=="material_study_not_final"]),"/25",flush=True)
