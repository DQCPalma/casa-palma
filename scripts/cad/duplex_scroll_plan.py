#!/usr/bin/env python3
"""Gerar os metadados da folha para apps/duplex-scroll a partir do DXF e do master.

Produz `apps/duplex-scroll/assets/plan.json`, todo em coordenadas do modelo (Blender, metros):

- `dims`: as 35 cotas DIMENSION do DXF, com a linha de cota na posição desenhada
  pelo arquiteto (defpoint) e os pontos de extensão (defpoint2/3);
- `labels`: nomes das divisões e títulos de piso;
- `rooms`: zonas de cada divisão (retângulos medidos nas paredes V08) para o
  varrimento de materiais;
- `sheet`: limites da folha, legenda e escala gráfica;
- `p1_sheet_offset`: translação que põe o piso 1 ao lado do piso 0 na folha, tal
  como no DXF. É o inverso do registo P1->P0 do modelo (docs/RECONSTRUCTION_V02.md),
  que continua a ser uma hipótese de estudo.

Uso:
    python scripts/cad/duplex_scroll_plan.py \
        "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" \
        apps/duplex-scroll/assets/plan.json
"""
import json
import math
import sys
from pathlib import Path

import ezdxf

ROT = -22.8276632962846
TRANSLATION = (-29468.160, -17840.376)
PLAN_SPLIT_X = 20239.87
FRACTION_L_BBOX = (20227.0, 27863.0, 20250.0, 27884.0)
# Registo do piso 1 sobre o piso 0 no master (RECONSTRUCTION_V02): +11,907 / +1,245 / +2,80 m.
P1_REGISTRATION = (11.907190828, 1.245186972, 2.80)


def to_model(x, y):
    c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
    return [round(x * c - y * s + TRANSLATION[0], 4), round(x * s + y * c + TRANSLATION[1], 4)]


def fmt(v):
    return f"{v:.2f}".replace(".", ",")


# Zonas por divisão para o varrimento de materiais, medidas nas paredes construídas V08
# (data/cad/model-walls-v34.json). Coordenadas do modelo construído, em ambos os pisos: são as
# do espaço do objeto de cada GLB, por isso valem também com o piso 1 deslocado na folha.
# Cada zona pode ter vários retângulos; a origem é a porta por onde a câmara entra.
ROOMS_P0 = [
    {"id": 1, "key": "hall", "name": "Hall", "origin": [9.21, -2.19],
     "rects": [[8.75, -2.19, 10.97, 1.18], [9.85, -2.0, 10.97, 1.65]]},  # + lanço da escada
    {"id": 2, "key": "corredor", "name": "Corredor", "rects": [[3.92, -2.19, 8.75, -1.08]], "origin": [8.75, -1.63]},
    {"id": 3, "key": "quarto", "name": "Quarto crianças", "rects": [[5.18, -0.95, 8.01, 3.57]], "origin": [7.55, -0.95]},
    {"id": 4, "key": "wc_quarto", "name": "WC crianças", "rects": [[8.16, 1.33, 10.97, 3.57]], "origin": [8.16, 2.61]},
    {"id": 5, "key": "suite", "name": "Suite principal", "rects": [[1.63, -0.47, 5.05, 3.57]], "origin": [4.55, -0.47]},
    {"id": 6, "key": "wc_suite", "name": "WC suite", "rects": [[1.63, -2.19, 3.92, -0.62]], "origin": [3.92, -1.63]},
    {"id": 7, "key": "varandas", "name": "Varandas", "rects": [[1.36, 3.57, 11.12, 5.0]], "origin": [6.2, 3.57]},
]
# Piso 1: open space. As fronteiras entre sala, cozinha e escritório são convenção visual.
ROOMS_P1 = [
    # sala e cozinha numa só zona: open space, revelado de uma vez a partir da saída da escada
    {"id": 1, "key": "sala_cozinha", "name": "Sala · cozinha", "origin": [10.35, 3.3],
     "rects": [[4.5, -1.56, 11.12, 4.9], [9.85, -0.4, 11.12, 4.2], [1.41, -0.5, 4.5, 4.9]]},
    {"id": 3, "key": "escritorio", "name": "Escritório", "rects": [[8.2, -2.34, 11.12, 0.3]], "origin": [8.6, 0.3]},
    {"id": 4, "key": "wc_social", "name": "WC social", "rects": [[1.41, -2.34, 4.15, -0.65]], "origin": [4.15, -1.0]},
    {"id": 5, "key": "terraco", "name": "Terraço", "origin": [6.05, -1.6],
     "rects": [[1.4, -8.35, 8.1, -2.34], [4.15, -2.34, 7.93, -1.56]]},
]
# Rótulos (posição de leitura, não o centro geométrico).
LABELS_P0 = [
    ("SUITE", 3.30, 1.75), ("QUARTO", 6.60, 2.55), ("HALL", 9.60, -0.15),
    ("WC", 2.80, -1.35), ("WC", 9.60, 2.55), ("CORREDOR", 6.05, -1.63),
]
LABELS_P1 = [  # já na posição da folha (piso 1 ao lado)
    ("COZINHA", 2.76, 2.88), ("SALA · JANTAR", 6.30, 1.10), ("ESCRITÓRIO", 8.85, -0.55),
    ("WC", 2.81, -1.24), ("TERRAÇO", 6.40, -4.25),
]


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("apps/duplex-scroll/assets/plan.json")
    doc = ezdxf.readfile(src)
    msp = doc.modelspace()
    x0, y0, x1, y1 = FRACTION_L_BBOX
    ox, oy, _ = P1_REGISTRATION

    dims = []
    for d in msp.query("DIMENSION"):
        tm = d.dxf.text_midpoint
        if not (x0 <= tm.x <= x1 and y0 <= tm.y <= y1):
            continue
        floor = "P0" if tm.x > PLAN_SPLIT_X else "P1"
        p2 = to_model(d.dxf.defpoint2.x, d.dxf.defpoint2.y)
        p3 = to_model(d.dxf.defpoint3.x, d.dxf.defpoint3.y)
        dp = to_model(d.dxf.defpoint.x, d.dxf.defpoint.y)
        ang = math.radians((d.dxf.angle or 0.0) + ROT)
        ux, uy = math.cos(ang), math.sin(ang)
        # pontos da linha de cota: projeção de p2/p3 sobre a reta que passa em dp com direção u
        def on_line(p):
            t = (p[0] - dp[0]) * ux + (p[1] - dp[1]) * uy
            return [round(dp[0] + t * ux, 4), round(dp[1] + t * uy, 4)]
        a, b = on_line(p2), on_line(p3)
        rec = {"floor": floor, "value": round(float(d.get_measurement()), 3),
               "text": fmt(float(d.get_measurement())), "ext": [p2, p3], "line": [a, b]}
        if floor == "P1":
            # piso 1 fica na posição da folha (v03), que é a do DXF: não mexer
            pass
        dims.append(rec)

    labels = [{"floor": "P0", "text": t, "pos": [x, y]} for t, x, y in LABELS_P0]
    labels += [{"floor": "P1", "text": t, "pos": [round(x - ox, 3), round(y - oy, 3)]} for t, x, y in LABELS_P1]

    sheet = {
        # folha A2 (594 × 420 mm) à escala 1:50 = 29,7 × 21,0 m, centrada nas duas plantas
        "format": "A2 · 1:50",
        "bounds": [-14.5, -12.7, 15.2, 8.3],
        "margin": 0.5,
        "plans_box": [-10.6, -9.3, 11.3, 4.9],
        "titles": [
            {"text": "PISO 1", "sub": "sala · cozinha · escritório · terraço", "pos": [-10.5, 5.9]},
            {"text": "PISO 0", "sub": "quartos · hall · escada", "pos": [1.36, 5.9]},
        ],
        "scale_bar": {"origin": [1.36, -4.3], "marks": [0, 1, 2, 5]},
        "north": [12.9, -5.0],
        "title_block": [7.4, -12.1, 14.6, -7.9],
    }

    data = {
        "frame": "Coordenadas do modelo Blender (metros). Em three.js: (x, z, -y).",
        "p1_registration": list(P1_REGISTRATION),
        "p1_sheet_offset": [-ox, -oy, -P1_REGISTRATION[2]],
        "cut_height": 1.2,
        "dims": dims,
        "labels": labels,
        "rooms": ROOMS_P0,
        "rooms_p1": ROOMS_P1,
        "front_door": {"gap": [8.76, 9.66], "y": -2.34, "center": [9.21, -2.265], "width": 0.90},
        "sheet": sheet,
        "sources": {
            "dxf": src.name,
            "walls": "P0_V07_wall / P1_V07_wall (objetos V08_CAD_*) do master v34",
            "note": "Cotas reais do DXF. Rótulos e zonas derivados das paredes medidas; não são áreas certificadas.",
        },
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{out}: {len(dims)} cotas, {len(labels)} rótulos, {len(ROOMS_P0)} zonas")


if __name__ == "__main__":
    main()
