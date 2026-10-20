#!/usr/bin/env python3
"""Inspecionar um DXF Casa Palma sem alterar o original. Dependência: ezdxf."""
import ezdxf
import json
import collections
import sys
from pathlib import Path

if len(sys.argv) < 2:
    raise SystemExit("Uso: python scripts/cad/inspect_dxf.py ficheiro.dxf [saida.json]")

src = Path(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) >= 3 else src.with_suffix(".inspection.json")
doc = ezdxf.readfile(src)
m = doc.modelspace()
report = {
    "source": src.name,
    "cad_version": doc.dxfversion,
    "header_insunits": doc.header.get("$INSUNITS"),
    "modelspace_entities": len(m),
    "layers_count": len(doc.layers),
    "entity_types": dict(collections.Counter(e.dxftype() for e in m)),
    "layers_by_entity_count": dict(collections.Counter(e.dxf.layer for e in m)),
    "dimension_measurements_raw": [round(float(e.get_measurement()), 5) for e in m.query("DIMENSION")],
    "notes": [
        "INSUNITS=4 denotes millimeters, but dimension measurements such as 1.11001 suggest drawing coordinates may represent meters. Validate scale against known dimensions before generating 3D.",
        "Geometry is not yet classified into floor plans or architectural wall solids.",
    ],
}
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Relatório: {out}")
