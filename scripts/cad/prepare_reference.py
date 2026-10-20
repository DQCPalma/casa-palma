"""Create a reversible 2D inspection reference; never infer architectural solids.

python scripts/cad/prepare_reference.py input.dxf output-directory
Dependencies: ezdxf. Output coordinates remain drawing units, NOT validated metres.
"""
import collections
import hashlib
import json
import math
import sys
from pathlib import Path
import ezdxf
from ezdxf import bbox, path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
doc = ezdxf.readfile(src)
model = doc.modelspace()
wall_bounds = bbox.extents(e for e in model if e.dxf.layer == "_PAREDES")
if not wall_bounds.has_data:
    raise SystemExit("No _PAREDES extent; selection must be reviewed.")
origin = list(wall_bounds.center)
# A review window, not a property boundary. Keep the adjacent terrace and annotations.
lo = [wall_bounds.extmin[i] - 8 for i in range(2)]
hi = [wall_bounds.extmax[i] + 8 for i in range(2)]
excluded_layers = {"_AUXILIARES", "_LINHAS_CORTE", "BYD", "BYD - RMC", "A-WALL-PATT", "_HATCH_PAV"}
curves, omitted, annotations = [], [], []
for e in model:
    reason = None
    if e.dxf.layer in excluded_layers:
        reason = "review-only excluded layer"
    elif e.dxftype() in {"TEXT", "MTEXT", "DIMENSION"}:
        annotations.append({"handle": e.dxf.handle, "layer": e.dxf.layer, "type": e.dxftype(),
                            "text": e.plain_text() if e.dxftype() != "DIMENSION" else str(e.get_measurement())})
        reason = "annotation retained in original and audit"
    elif e.dxftype() not in {"LINE", "LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "SPLINE", "ELLIPSE"}:
        reason = "unsupported type; original retained"
    if reason:
        omitted.append({"handle": e.dxf.handle, "type": e.dxftype(), "layer": e.dxf.layer, "reason": reason})
        continue
    try:
        points = [list(v) for v in path.make_path(e).flattening(distance=0.002)]
    except Exception as exc:
        omitted.append({"handle": e.dxf.handle, "reason": str(exc)})
        continue
    if len(points) < 2 or not all(
        all(math.isfinite(v) for v in p) and abs(p[2]) < 0.01
        and all(lo[i] <= p[i] <= hi[i] for i in range(2)) for p in points
    ):
        omitted.append({"handle": e.dxf.handle, "reason": "outside review window or non-planar"})
        continue
    curves.append({"handle": e.dxf.handle, "layer": e.dxf.layer,
                   "points": [[p[i] - origin[i] for i in range(3)] for p in points]})
result = {"source": src.as_posix(), "sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
          "status": "2d-reference-only-not-approved-geometry", "units": "drawing_units",
          "source_insunits": doc.units, "translation_origin": origin, "scale_applied": 1,
          "window": {"min": lo, "max": hi}, "curve_tolerance_drawing_units": 0.002,
          "curves": curves, "omitted": omitted, "annotations": annotations}
(out / "reference.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
# SVG overview is directly inspectable and independent of Blender.
colors = {"_PAREDES": "#203c37", "VÃOS": "#b77028", "_MOBILIÁRIO": "#9b927c", "MOB": "#9b927c"}
lines = []
for c in curves:
    pts = " ".join(f"{p[0]:.5f},{-p[1]:.5f}" for p in c["points"])
    lines.append(f'<polyline points="{pts}" stroke="{colors.get(c["layer"], "#899b9a")}"/>')
svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-22 -19 44 38"><rect x="-22" y="-19" width="44" height="38" fill="#faf9f5"/><g fill="none" stroke-width=".025">' + "".join(lines) + '</g></svg>'
(out / "reference.svg").write_text(svg, encoding="utf-8")
print(json.dumps({"curves": len(curves), "omitted": len(omitted), "origin": origin,
                  "layers": dict(collections.Counter(c["layer"] for c in curves))}, ensure_ascii=False))
