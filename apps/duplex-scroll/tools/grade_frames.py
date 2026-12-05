"""Grade de cor dos frames Cycles (revisão 6), ajustada contra as renders do Vizmaker.

Mesma fórmula da grade da página (`GRADE` em src/ink.js), em espaço de ecrã: gama, contraste em S,
ganho e elevação por canal, saturação. Há dois conjuntos de parâmetros, interior e terraço,
misturados frame a frame pelo `outdoor` do percurso (cams.json).

    python tools/grade_frames.py cams.json frames_in frames_out [--params grade.json]
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

# [contraste, saturação, gama, ganho R, G, B, elevação R, G, B] (deltas; zeros = sem grade)
INTERIOR = [-0.169, -0.120, -0.039, -0.014, -0.049, -0.106, 0.020, 0.025, 0.036]
TERRACE = [0.20, 0.12, 0.08, -0.06, -0.14, -0.25, 0.06, 0.02, -0.01]  # ajustado à mão: céu dourado


def read_grades(path=None):
    if path is None:
        return INTERIOR, TERRACE
    params = json.loads(Path(path).read_text(encoding="utf-8"))
    grades = params["interior"], params["terrace"]
    if not all(len(g) == 9 for g in grades):
        raise ValueError("Each grade must have nine values")
    return grades


def grade_at(im, outdoor, grades):
    return grade(im, [a + (b - a) * outdoor for a, b in zip(*grades)])


def luts(P):
    c, _, gm = P[0], P[1], P[2]
    out = []
    for ch in range(3):
        gain, lift = P[3 + ch], P[6 + ch]
        t = []
        for i in range(256):
            g = (i / 255) ** (1 + gm)
            g = g + c * (2 * g - 1) * g * (1 - g) * 2
            g = g * (1 + gain) + lift * (1 - g)
            t.append(max(0, min(255, round(g * 255))))
        out += t
    return out


def grade(im, P):
    im = im.point(luts(P))
    return ImageEnhance.Color(im).enhance(1 + P[1]) if abs(P[1]) > 1e-4 else im


if __name__ == "__main__":
    cams, src, dst = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    dst.mkdir(parents=True, exist_ok=True)
    frames = json.loads(cams.read_text(encoding="utf-8"))["frames"]
    n = 0
    for f in frames:
        a, b = src / f"{f['name']}.jpg", dst / f"{f['name']}.jpg"
        if not a.exists() or b.exists():
            continue
        w = f.get("outdoor", 0)
        P = [x + (y - x) * w for x, y in zip(INTERIOR, TERRACE)]
        grade(Image.open(a).convert("RGB"), P).save(b, quality=94)
        n += 1
    print(f"{n} frames com grade em {dst}")
