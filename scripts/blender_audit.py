"""Read-only saved-scene audit. blender -b --disable-autoexec file.blend -P this.py -- report.json"""
import bpy
import json
import sys
from collections import Counter
from pathlib import Path
from mathutils import Vector

rows = []
membership = {}
for collection in bpy.data.collections:
    for member in collection.objects:
        membership.setdefault(member.name, []).append(collection.name)
for obj in bpy.data.objects:
    bounds = [obj.matrix_world @ Vector(p) for p in obj.bound_box] if obj.type in {"MESH", "CURVE", "SURFACE", "FONT"} else []
    rows.append({
        "name": obj.name, "type": obj.type,
        "collections": membership.get(obj.name, []),
        "location": list(obj.location), "scale": list(obj.scale),
        "hidden": obj.hide_viewport, "hide_render": obj.hide_render,
        "vertices": len(obj.data.vertices) if obj.type == "MESH" else None,
        "edges": len(obj.data.edges) if obj.type == "MESH" else None,
        "polygons": len(obj.data.polygons) if obj.type == "MESH" else None,
        "min": [min(p[i] for p in bounds) for i in range(3)] if bounds else None,
        "max": [max(p[i] for p in bounds) for i in range(3)] if bounds else None,
    })
report = {
    "source": bpy.data.filepath, "blender": bpy.app.version_string,
    "units": {"system": bpy.context.scene.unit_settings.system, "scale_length": bpy.context.scene.unit_settings.scale_length},
    "objects": len(rows), "types": dict(Counter(r["type"] for r in rows)),
    "collections": [{"name": c.name, "objects": len(c.objects), "hidden": c.hide_viewport} for c in bpy.data.collections],
    "viewports": [{"distance": a.spaces.active.region_3d.view_distance,
                   "location": list(a.spaces.active.region_3d.view_location),
                   "clip_start": a.spaces.active.clip_start, "clip_end": a.spaces.active.clip_end}
                  for s in bpy.data.screens for a in s.areas if a.type == "VIEW_3D"],
    "bounds": {k: [fn(r[k][i] for r in rows if r[k]) for i in range(3)]
               for k, fn in [("min", min), ("max", max)]} if any(r["min"] for r in rows) else None,
    "collection_bounds": {
        name: {"min": [min(r["min"][i] for r in subset) for i in range(3)],
               "max": [max(r["max"][i] for r in subset) for i in range(3)]}
        for name in ["_PAREDES", "VÃOS", "MOB", "Collection"]
        if (subset := [r for r in rows if name in r["collections"] and r["min"]])
    },
    "sample_items": [r for r in rows if "_PAREDES" in r["collections"]][:5],
    "scope": "All data objects, including hidden block definitions; bounds are not evaluated visible-scene bounds.",
}
if "--full" in sys.argv:
    report["items"] = rows
target = Path(sys.argv[sys.argv.index("--") + 1])
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in report.items() if k != "items"}, ensure_ascii=False))
