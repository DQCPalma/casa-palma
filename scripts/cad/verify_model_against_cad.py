#!/usr/bin/env python3
"""Confrontar as paredes do master Blender com a layer _PAREDES do DXF, piso a piso.

Mede o desvio nos dois sentidos (modelo->CAD e CAD->modelo), identifica as zonas do
CAD sem correspondência no modelo e verifica a largura livre do corredor do piso 0
contra a cota de 1,11 m.

Uso:
    python scripts/cad/verify_model_against_cad.py \
        "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" \
        data/cad/model-walls-v34.json \
        data/cad/2026-10-15-model-validation.json

Dependências: ezdxf, shapely (ver scripts/cad/requirements.txt).
O ficheiro de paredes do modelo é produzido por scripts/blender_export_walls.py.

Limites: compara traçados de parede em planta. Não valida espessuras, vãos, pé-direito,
cotas de nível, nem compatibilização com arquitetura. Não certifica obra.
"""
import json
import math
import statistics
import sys
from pathlib import Path

import ezdxf
from shapely.affinity import translate
from shapely.geometry import LineString
from shapely.ops import unary_union

# Registo do DXF no master: rotação do edifício e translação únicas, iguais nos dois pisos.
BUILDING_ROTATION_DEG = 22.8276632962846
MODEL_TRANSLATION = (-29468.160, -17840.376)
PLAN_SPLIT_X = 20239.87
FRACTION_L_BBOX = (20227.0, 27863.0, 20250.0, 27884.0)
WALL_LAYER = "_PAREDES"
# Pegadas CAD importadas na v03 (referência) e paredes construídas V08 (as que
# as cenas de render usam). Ver scripts/blender_export_walls.py.
COLLECTION_OF = {"P0": "P0_architecture_wall", "P1": "P1_architecture_wall"}
BUILT_COLLECTION_OF = {"P0": "P0_V07_wall", "P1": "P1_V07_wall"}
SAMPLE_STEP_M = 0.10
UNMATCHED_THRESHOLD_M = 0.30
# Cota CAD 1.11001 m, já em coordenadas do modelo.
CORRIDOR_PROBE_X = 6.983
CORRIDOR_NOMINAL_M = 1.11


def to_model(x: float, y: float) -> tuple:
    c = math.cos(math.radians(-BUILDING_ROTATION_DEG))
    s = math.sin(math.radians(-BUILDING_ROTATION_DEG))
    return (x * c - y * s + MODEL_TRANSLATION[0], x * s + y * c + MODEL_TRANSLATION[1])


def read_cad_walls(path: Path) -> dict:
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    x0, y0, x1, y1 = FRACTION_L_BBOX
    out = {"P0": [], "P1": []}
    for e in msp.query("LINE LWPOLYLINE"):
        if e.dxf.layer != WALL_LAYER:
            continue
        if e.dxftype() == "LINE":
            pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]
        else:
            pts = [(p[0], p[1]) for p in e.get_points("xy")]
        pts = [p for p in pts if x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
        if len(pts) < 2:
            continue
        floor = "P0" if sum(p[0] for p in pts) / len(pts) > PLAN_SPLIT_X else "P1"
        out[floor].append([to_model(*p) for p in pts])
    return out


def sample(lines, step=SAMPLE_STEP_M):
    pts = []
    for ln in lines:
        n = max(2, int(ln.length / step))
        pts += [ln.interpolate(i / n, normalized=True) for i in range(n + 1)]
    return pts


def residuals(points, target):
    return sorted((target.distance(p), p.x, p.y) for p in points)


def stats(dists):
    d = [v[0] for v in dists]
    return {
        "samples": len(d),
        "median_mm": round(1000 * statistics.median(d), 2),
        "p90_mm": round(1000 * d[int(0.90 * len(d))], 2),
        "p99_mm": round(1000 * d[int(0.99 * len(d))], 2),
        "max_mm": round(1000 * d[-1], 2),
        "within_10mm_pct": round(100 * sum(1 for v in d if v <= 0.010) / len(d), 2),
        "within_50mm_pct": round(100 * sum(1 for v in d if v <= 0.050) / len(d), 2),
    }


def corridor_check(model_lines):
    probe = LineString([(CORRIDOR_PROBE_X, -8.0), (CORRIDOR_PROBE_X, 6.0)])
    ys = set()
    for ln in model_lines:
        inter = ln.intersection(probe)
        if inter.is_empty:
            continue
        if inter.geom_type == "Point":
            ys.add(round(inter.y, 4))
        elif inter.geom_type == "MultiPoint":
            ys.update(round(p.y, 4) for p in inter.geoms)
    ys = sorted(ys)
    gaps = [
        {"from_y": a, "to_y": b, "width_m": round(b - a, 4)}
        for a, b in zip(ys, ys[1:])
    ]
    best = min(gaps, key=lambda g: abs(g["width_m"] - CORRIDOR_NOMINAL_M), default=None)
    return {
        "probe_x_m": CORRIDOR_PROBE_X,
        "nominal_m": CORRIDOR_NOMINAL_M,
        "gaps": gaps,
        "closest_gap": best,
        "delta_mm": round(1000 * (best["width_m"] - CORRIDOR_NOMINAL_M), 3) if best else None,
    }


def built_check(built_lines, ref_lines):
    """Comparar as paredes construídas V08 com a pegada de referência v03.

    No piso 1 a geração construída está transladada para assentar sobre o piso 0,
    por isso procura-se a translação que melhor a sobrepõe.
    """
    ub = unary_union(built_lines)
    ur = unary_union(ref_lines)
    pts = sample(built_lines, 0.20)
    bb, rb = ub.bounds, ur.bounds
    best = None
    base = (bb[0] - rb[0], bb[1] - rb[1])
    for step, rng in ((0.5, 12), (0.1, 10), (0.01, 10)):
        bx, by = (best[1], best[2]) if best else base
        for i in range(-rng, rng + 1):
            for j in range(-rng, rng + 1):
                dx, dy = bx + i * step, by + j * step
                med = statistics.median(translate(ur, dx, dy).distance(p) for p in pts)
                if best is None or med < best[0]:
                    best = (med, dx, dy)
    _, dx, dy = best
    moved = translate(ur, dx, dy)
    d = residuals(sample(built_lines, SAMPLE_STEP_M), moved)
    out = stats(d)
    out["stacking_translation_m"] = [round(dx, 3), round(dy, 3)]
    return out


def main() -> None:
    if len(sys.argv) < 3:
        raise SystemExit(
            "Uso: python scripts/cad/verify_model_against_cad.py ficheiro.dxf "
            "model-walls.json [saida.json]"
        )
    dxf_path = Path(sys.argv[1])
    walls_path = Path(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) >= 4 else Path("data/cad/model-validation.json")

    cad = read_cad_walls(dxf_path)
    model_raw = json.loads(walls_path.read_text(encoding="utf-8"))
    model = model_raw.get("collections", model_raw)

    report = {
        "dxf": dxf_path.name,
        "model_walls": str(walls_path),
        "source_blend": model_raw.get("source_blend"),
        "registration": {
            "rotation_deg": -BUILDING_ROTATION_DEG,
            "translation_m": list(MODEL_TRANSLATION),
            "note": "Ajuste único; o mesmo serve os dois pisos.",
        },
        "floors": {},
        "limits": [
            "Compara traçados de parede em planta; não valida espessuras, vãos nem pé-direito.",
            "Não é levantamento da obra nem certificação de execução.",
        ],
    }

    for floor, col in COLLECTION_OF.items():
        cad_lines = [LineString(p) for p in cad[floor] if len(p) >= 2]
        mod_lines = [LineString(sg) for sg in model.get(col, []) if sg[0] != sg[1]]
        if not cad_lines or not mod_lines:
            report["floors"][floor] = {"error": "sem geometria para comparar"}
            continue
        cu = unary_union(cad_lines)
        mu = unary_union(mod_lines)
        fwd = residuals(sample(mod_lines), cu)
        rev = residuals(sample(cad_lines), mu)
        unmatched = [r for r in rev if r[0] > UNMATCHED_THRESHOLD_M]
        entry = {
            "cad_segments": len(cad_lines),
            "model_segments": len(mod_lines),
            "model_to_cad": stats(fwd),
            "cad_to_model": stats(rev),
            "cad_points_without_model_wall": {
                "threshold_mm": int(UNMATCHED_THRESHOLD_M * 1000),
                "count": len(unmatched),
            },
        }
        if unmatched:
            xs = [u[1] for u in unmatched]
            ys = [u[2] for u in unmatched]
            entry["cad_points_without_model_wall"]["bbox_model_m"] = [
                round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)
            ]
        built = [LineString(sg) for sg in model.get(BUILT_COLLECTION_OF[floor], []) if sg[0] != sg[1]]
        if built:
            entry["built_vs_reference"] = built_check(built, mod_lines)
            if floor == "P0":
                entry["corridor_1_11_built"] = corridor_check(built)
        if floor == "P0":
            entry["corridor_1_11_reference"] = corridor_check(mod_lines)
        report["floors"][floor] = entry

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Relatório: {out}")
    for floor, e in report["floors"].items():
        if "error" in e:
            print(f"{floor}: {e['error']}")
            continue
        print(
            f"{floor}: modelo->CAD mediana {e['model_to_cad']['median_mm']} mm, "
            f"{e['model_to_cad']['within_50mm_pct']}% dentro de 50 mm | "
            f"CAD sem parede no modelo: {e['cad_points_without_model_wall']['count']} pontos"
        )
    c = report["floors"].get("P0", {}).get("corridor_1_11_built") or report["floors"].get("P0", {}).get("corridor_1_11_reference")
    if c and c["closest_gap"]:
        print(
            f"Corredor P0: vão livre {c['closest_gap']['width_m']} m "
            f"vs cota {c['nominal_m']} m (delta {c['delta_mm']} mm)"
        )


if __name__ == "__main__":
    main()
