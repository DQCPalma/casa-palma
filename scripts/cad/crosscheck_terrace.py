#!/usr/bin/env python3
"""Cruzar as cotas CAD do terraço com a planta cotada extraída do modelo.

Dois trabalhos independentes mediram o mesmo terraço em sentidos opostos:

- `model/terrace-plan/Casa_Palma_Terraco_Cotado.dxf` saiu do master v34 para DXF;
- `data/cad/2026-10-15-dimensions.json` veio do DXF de arquitetura para o master.

Este script confronta os dois. As cotas CAD vêm no referencial da pegada v03; as do
modelo estão no referencial construído, com o piso 1 assente sobre o piso 0. A
translação de empilhamento é lida de `data/cad/2026-10-15-model-validation.json`,
onde foi medida, em vez de ser fixada à mão.

Uso:
    python scripts/cad/crosscheck_terrace.py \
        data/cad/2026-10-15-dimensions.json \
        data/cad/2026-10-15-model-validation.json \
        model/terrace-plan/Casa_Palma_Terraco_Cotado.dxf \
        data/cad/2026-11-25-terrace-crosscheck.json

Dependência: ezdxf.

Limites: compara valores de cota e o contorno da laje. Não valida alturas, estrutura,
drenagem, guardas nem profundidade de plantação. Não certifica obra.
"""
import json
import sys
from pathlib import Path

import ezdxf

TERRACE_LABEL = "Terraço"
SLAB_LAYER = "LAJE"
MATCH_TOLERANCE_MM = 5.0


def slab_outline(dxf_path: Path):
    """Contorno da laje na planta geral: a maior polilinha da layer LAJE."""
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    best = None
    for e in msp.query("LWPOLYLINE"):
        if e.dxf.layer != SLAB_LAYER:
            continue
        pts = [(p[0], p[1]) for p in e.get_points("xy")]
        if len(pts) < 4:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        span = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if best is None or span > best[0]:
            best = (span, min(xs), max(xs), min(ys), max(ys))
    values = sorted({round(float(d.get_measurement()), 4) for d in msp.query("DIMENSION")})
    return best, values


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(
            "Uso: python scripts/cad/crosscheck_terrace.py dimensions.json "
            "model-validation.json terraco.dxf [saida.json]"
        )
    dims_path, val_path, dxf_path = (Path(a) for a in sys.argv[1:4])
    out = Path(sys.argv[4]) if len(sys.argv) >= 5 else Path("data/cad/terrace-crosscheck.json")

    dims = json.loads(dims_path.read_text(encoding="utf-8"))
    val = json.loads(val_path.read_text(encoding="utf-8"))
    dx, dy = val["floors"]["P1"]["built_vs_reference"]["stacking_translation_m"]

    cad = [
        r for r in dims["dimensions"]
        if r["floor"] == "P1" and r["nearest_room_label"] == TERRACE_LABEL
    ]
    best, model_values = slab_outline(dxf_path)
    _, sx0, sx1, sy0, sy1 = best

    rows = []
    xs, ys = [], []
    for r in sorted(cad, key=lambda r: -r["measurement_m"]):
        a = [round(r["model_defpoint2"][0] + dx, 4), round(r["model_defpoint2"][1] + dy, 4)]
        b = [round(r["model_defpoint3"][0] + dx, 4), round(r["model_defpoint3"][1] + dy, 4)]
        xs += [a[0], b[0]]
        ys += [a[1], b[1]]
        nearest = min(model_values, key=lambda w: abs(w - r["measurement_m"]))
        delta_mm = round(1000 * (nearest - r["measurement_m"]), 2)
        rows.append({
            "cad_m": r["measurement_m"],
            "model_m": nearest,
            "delta_mm": delta_mm,
            "matched": abs(delta_mm) <= MATCH_TOLERANCE_MM,
            "built_defpoint2": a,
            "built_defpoint3": b,
        })

    report = {
        "cad_dimensions_file": str(dims_path),
        "model_plan_dxf": str(dxf_path),
        "stacking_translation_m": [dx, dy],
        "cad_dimension_count": len(rows),
        "matched_within_mm": MATCH_TOLERANCE_MM,
        "matched_count": sum(1 for r in rows if r["matched"]),
        "max_abs_delta_mm": max(abs(r["delta_mm"]) for r in rows) if rows else None,
        "dimensions": rows,
        "cad_dimension_extent_built_frame": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
        },
        "model_slab_outline": {
            "x": [round(sx0, 4), round(sx1, 4)],
            "y": [round(sy0, 4), round(sy1, 4)],
            "width_m": round(sx1 - sx0, 4),
            "depth_m": round(sy1 - sy0, 4),
        },
        "corner_delta_mm": {
            "x_min": round(1000 * (min(xs) - sx0), 2),
            "x_max": round(1000 * (max(xs) - sx1), 2),
            "y_min": round(1000 * (min(ys) - sy0), 2),
            "y_max": round(1000 * (max(ys) - sy1), 2),
        },
        "limits": [
            "Compara valores de cota e o contorno da laje em planta.",
            "Não valida alturas, estrutura, drenagem, guardas nem profundidade de plantação.",
            "Não é levantamento da obra nem certificação de execução.",
        ],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Relatório: {out}")
    print(f"Translação de empilhamento usada: {dx}, {dy} m")
    for r in rows:
        print(f"  CAD {r['cad_m']:.4f} m  ->  modelo {r['model_m']:.4f} m   {r['delta_mm']:+.2f} mm")
    c = report["corner_delta_mm"]
    s = report["model_slab_outline"]
    print(f"Laje do modelo: {s['width_m']} x {s['depth_m']} m")
    print(
        "Cantos (cotas CAD vs laje do modelo): "
        f"x {c['x_min']:+.2f} / {c['x_max']:+.2f} mm, y {c['y_min']:+.2f} / {c['y_max']:+.2f} mm"
    )


if __name__ == "__main__":
    main()
