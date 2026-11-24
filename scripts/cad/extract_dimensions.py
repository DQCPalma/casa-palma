#!/usr/bin/env python3
"""Extrair, localizar e classificar por piso as cotas DIMENSION do DXF da Fração L.

Não altera o DXF. Produz um JSON com cada cota, o piso a que pertence, o eixo em que
foi medida e o desvio entre o valor cotado e a distância entre os pontos de extensão.

Uso:
    python scripts/cad/extract_dimensions.py \
        "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" \
        data/cad/2026-10-15-dimensions.json

Dependência: ezdxf (ver scripts/cad/requirements.txt).

Limites: o ficheiro contém várias frações. Só a Fração L é classificada; o resto do
desenho é ignorado. A classificação P0/P1 segue a convenção do master Blender
(P0 = quartos/suíte/hall/WC; P1 = sala/cozinha/jantar/escritório/terraço) e é
derivada da posição das etiquetas de compartimento, não de uma cota de nível.
"""
import json
import math
import sys
from pathlib import Path

import ezdxf

# Fronteira em X entre as duas plantas da Fração L, lida no intervalo vazio
# entre os pontos da layer _PAREDES de cada planta (20239.33 .. 20240.41).
PLAN_SPLIT_X = 20239.87
# As plantas da Fração L vivem nesta janela; o resto da folha são outras frações.
FRACTION_L_BBOX = (20227.0, 27863.0, 20250.0, 27884.0)
LABEL_LAYERS = ("TID", "TAR")
# Registo do DXF no master Blender: ajuste único, igual nos dois pisos.
# Ver docs/CAD_VALIDATION_2026-11-24.md e scripts/cad/verify_model_against_cad.py.
MODEL_ROTATION_DEG = -22.8276632962846
MODEL_TRANSLATION = (-29468.160, -17840.376)


def to_model(x: float, y: float) -> list:
    """Converter coordenadas do DXF em coordenadas do master Blender v34."""
    c = math.cos(math.radians(MODEL_ROTATION_DEG))
    s = math.sin(math.radians(MODEL_ROTATION_DEG))
    return [
        round(x * c - y * s + MODEL_TRANSLATION[0], 4),
        round(x * s + y * c + MODEL_TRANSLATION[1], 4),
    ]


def in_fraction_l(x: float, y: float) -> bool:
    x0, y0, x1, y1 = FRACTION_L_BBOX
    return x0 <= x <= x1 and y0 <= y <= y1


def floor_of(x: float) -> str:
    """Planta direita = P0 (quartos); planta esquerda = P1 (sala/cozinha)."""
    return "P0" if x > PLAN_SPLIT_X else "P1"


def read_labels(msp):
    labels = []
    for e in msp.query("MTEXT TEXT"):
        if e.dxf.layer not in LABEL_LAYERS:
            continue
        ins = e.dxf.insert
        if not in_fraction_l(ins.x, ins.y):
            continue
        text = " ".join((e.text if e.dxftype() == "MTEXT" else e.dxf.text).split())
        labels.append({"text": text, "x": ins.x, "y": ins.y, "floor": floor_of(ins.x)})
    return labels


def nearest_label(labels, x, y, floor):
    best, best_d = None, None
    for lab in labels:
        if lab["floor"] != floor or lab["text"].endswith("m²"):
            continue
        d = math.dist((x, y), (lab["x"], lab["y"]))
        if best_d is None or d < best_d:
            best, best_d = lab, d
    if best is None:
        return None, None
    return best["text"], round(best_d, 3)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(
            "Uso: python scripts/cad/extract_dimensions.py ficheiro.dxf [saida.json]"
        )
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) >= 3 else src.with_suffix(".dimensions.json")

    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    labels = read_labels(msp)

    records = []
    for i, d in enumerate(msp.query("DIMENSION")):
        tm = d.dxf.text_midpoint
        if not in_fraction_l(tm.x, tm.y):
            continue
        measurement = float(d.get_measurement())
        p2 = d.dxf.get("defpoint2", None)
        p3 = d.dxf.get("defpoint3", None)
        span = math.dist((p2.x, p2.y), (p3.x, p3.y)) if p2 and p3 else None
        angle = d.dxf.get("angle", None)
        floor = floor_of(tm.x)
        room, room_dist = nearest_label(labels, tm.x, tm.y, floor)
        records.append(
            {
                "index": i,
                "floor": floor,
                "measurement_m": round(measurement, 5),
                "extension_span_m": round(span, 5) if span is not None else None,
                "projection_delta_mm": round((span - measurement) * 1000, 1)
                if span is not None
                else None,
                "axis_angle_deg": round(angle, 4) if angle is not None else None,
                "layer": d.dxf.layer,
                "text_override": d.dxf.get("text", ""),
                "text_midpoint": [round(tm.x, 4), round(tm.y, 4)],
                "defpoint2": [round(p2.x, 4), round(p2.y, 4)] if p2 else None,
                "defpoint3": [round(p3.x, 4), round(p3.y, 4)] if p3 else None,
                "model_defpoint2": to_model(p2.x, p2.y) if p2 else None,
                "model_defpoint3": to_model(p3.x, p3.y) if p3 else None,
                "nearest_room_label": room,
                "nearest_room_distance_m": room_dist,
            }
        )

    angles = sorted({r["axis_angle_deg"] for r in records if r["axis_angle_deg"] is not None})
    building_rotation = round(min(angles) - 180.0, 6) if angles else None

    report = {
        "source": src.name,
        "cad_version": doc.dxfversion,
        "header_insunits": doc.header.get("$INSUNITS"),
        "unit_metre_per_drawing_unit": 1.0,
        "unit_evidence": (
            "Polígonos de varanda da layer VIF medem 1.810 e 1.798 u² contra o rótulo "
            "de área do próprio CAD de 1.81 m² (razão 0.9999 e 0.9932). Logo 1 unidade "
            "de desenho = 1 metro e o $INSUNITS=4 (milímetros) do cabeçalho está errado."
        ),
        "plan_split_x": PLAN_SPLIT_X,
        "floor_convention": (
            "P0 = planta à direita do corte (Suíte, Hall, I.S., Varandas); "
            "P1 = planta à esquerda (Sala, Cozinha, Terraço). Segue a convenção de "
            "coleções do master Blender."
        ),
        "building_rotation_deg": building_rotation,
        "dimension_axes_deg": angles,
        "model_transform": {
            "rotation_deg": MODEL_ROTATION_DEG,
            "translation_m": list(MODEL_TRANSLATION),
            "note": (
                "Aplicar a coordenadas do DXF para obter coordenadas do master Blender v34. "
                "Ajuste único, igual nos dois pisos."
            ),
        },
        "dimensions_total": len(records),
        "dimensions_by_floor": {
            "P0": sum(1 for r in records if r["floor"] == "P0"),
            "P1": sum(1 for r in records if r["floor"] == "P1"),
        },
        "room_labels": labels,
        "dimensions": records,
        "limits": [
            "Cotas lidas do desenho recebido; não constituem levantamento da obra.",
            "A classificação por piso deriva das etiquetas de compartimento, não de cotas de nível.",
            "Não valida espessuras, vãos, pé-direito nem compatibilização com arquitetura.",
        ],
    }

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Relatório: {out}")
    print(f"Cotas Fração L: {len(records)} (P0 {report['dimensions_by_floor']['P0']}, "
          f"P1 {report['dimensions_by_floor']['P1']}) | rotação {building_rotation}°")


if __name__ == "__main__":
    main()
