"""Casa Palma: render existing Blender camera viewpoints without changing master geometry.

Usage:
  blender -b model/blender/Casa_Palma_Master_v16.blend \
      --python scripts/render_review_v16.py -- --out review-output --resolution 1280x720 --samples 32
"""
import argparse, hashlib, json, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--out", default="review-output")
parser.add_argument("--resolution", default="1280x720")
parser.add_argument("--samples", type=int, default=32)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
WIDTH, HEIGHT = (int(x) for x in args.resolution.split("x"))
out = (ROOT / args.out).resolve()
out.mkdir(parents=True, exist_ok=True)

views08 = {v["id"]: v for v in json.loads((ROOT / "model/visual-v08/views.json").read_text())}
views15 = {v["id"]: v for v in json.loads((ROOT / "model/visual-v15/views.json").read_text())}
ids = [
    "wide-a", "wide-b",
    "living-a", "living-b", "living-detail",
    "kitchen-a", "kitchen-b",
    "dining-a", "dining-b",
    "sideboards",
]
records = []
for num, shot in enumerate(ids, 1):
    v = views08.get(shot) or views15.get(shot)
    if not v:
        records.append({"shot": shot, "status": "missing_view_definition"})
        continue
    scene = bpy.data.scenes.get(v.get("scene", "CP_V08_P1"))
    if scene is None:
        records.append({"shot": shot, "status": "missing_scene"})
        continue
    camera = bpy.data.objects.get(v.get("camera", ""))
    if camera is None and all(k in v for k in ("position", "target", "lens")):
        cam_data = bpy.data.cameras.new("REVIEW_CAM_" + shot)
        camera = bpy.data.objects.new("REVIEW_CAM_" + shot, cam_data)
        scene.collection.objects.link(camera)
        camera.location = v["position"]
        direction = Vector(v["target"]) - camera.location
        camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = float(v["lens"])
    if camera is None:
        records.append({"shot": shot, "status": "missing_camera"})
        continue

    scene.camera = camera
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = WIDTH
    scene.render.resolution_y = HEIGHT
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    scene.render.threads_mode = "AUTO"
    scene.render.filepath = str(out / f"{num:02d}_{shot}.jpg")
    start = time.monotonic()
    print(f"CASA_PALMA_START {num:02d}/10 {shot}", flush=True)
    try:
        bpy.ops.render.render(write_still=True, scene=scene.name)
        file = Path(scene.render.filepath)
        rec = {
            "shot": shot, "room": v["room"], "scene": scene.name,
            "camera": camera.name, "source": "Casa_Palma_Master_v16.blend",
            "width": WIDTH, "height": HEIGHT, "cycles_cpu_samples": args.samples,
            "file": file.name, "seconds": round(time.monotonic() - start, 1),
            "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
            "status": "rendered_preview_not_architecturally_approved",
        }
        records.append(rec)
        print(f"CASA_PALMA_DONE {shot} {rec['seconds']}s", flush=True)
    except Exception as exc:
        records.append({"shot": shot, "status": "error", "error": str(exc)})
        print(f"CASA_PALMA_ERROR {shot} {exc}", flush=True)
(out / "manifest.json").write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
succeeded = sum(r["status"].startswith("rendered") for r in records)
print(f"CASA_PALMA_RENDERED {succeeded}/10", flush=True)
if succeeded < 10:
    sys.exit(2)
