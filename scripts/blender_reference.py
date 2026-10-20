"""Build a separate inspection .blend from prepared CAD paths.

blender -b --factory-startup -P scripts/blender_reference.py -- reference.json output.blend
Original imported master is never opened or modified by this script.
"""
import bpy
import json
import sys
from pathlib import Path
from collections import defaultdict
from mathutils import Quaternion

args = sys.argv[sys.argv.index("--") + 1:]
data = json.loads(Path(args[0]).read_text(encoding="utf-8"))
target = Path(args[1]).resolve()
if target.exists():
    raise RuntimeError("Refusing to overwrite an existing Blender reference.")
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
scene = bpy.context.scene
scene.unit_settings.system = "NONE"
scene["status"] = data["status"]
scene["source_sha256"] = data["sha256"]
scene["source_origin"] = data["translation_origin"]
scene["units_warning"] = "Drawing units preserved. INSUNITS conflicts with dimensions. No metric approval."
group = bpy.data.collections.new("CAD_REFERENCE_2D_UNVALIDATED")
scene.collection.children.link(group)
layers = defaultdict(list)
for row in data["curves"]:
    layers[row["layer"]].append(row)
for name, rows in layers.items():
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    for row in rows:
        spline = curve.splines.new("POLY")
        spline.points.add(len(row["points"]) - 1)
        for p, xyz in zip(spline.points, row["points"]):
            p.co = (*xyz, 1)
    obj = bpy.data.objects.new(name, curve)
    obj["source_handles"] = ",".join(row["handle"] for row in rows)
    obj["reference_only"] = True
    group.objects.link(obj)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "ORTHO"
            space.region_3d.view_rotation = Quaternion((1, 0, 0, 0))
            space.region_3d.view_location = (0, 0, 0)
            space.region_3d.view_distance = 35
            space.clip_start, space.clip_end = 0.01, 1000
            space.overlay.show_floor = False
text = bpy.data.texts.new("READ_ME")
text.write("CASA PALMA | CAD 2D reference only\nSource master preserved separately.\n"
           "One curve object per layer; source handles retained.\n"
           "Both plan groups retain their drawing positions. They are NOT stacked floors.\n"
           "No extrusion, dimensional correction or architectural approval has been applied.\n")
target.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target))
print(f"Saved {len(layers)} layer objects to {target}")
