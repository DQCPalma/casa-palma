"""Monta o vídeo da revisão 6: frames Cycles com grade e legendas + troços da visita three.js.

O Cycles cobre o hall → escada (até a câmara entrar no vazio da laje) e o piso 1 do topo da escada
ao fim no terraço. A folha inicial, a subida pelo vazio e o interlúdio em que o piso 1 assenta são
efeitos da página (cortes, traço) e ficam com os frames da gravação three.js. Nas junções, uma
transição cruzada. A numeração segue a gravação: 45 frames parados no início, 4 230 de movimento
e 90 parados no fim.

    python tools/compose_cycles.py cams.json threejs_frames cycles_frames overlay_frames out_dir
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from grade_frames import grade_at, read_grades  # noqa: E402

HOLD0, HOLD1 = 45, 90
# índices de movimento [início, fim] cobertos pelo Cycles e duração das transições (frames)
RANGES = [(486, 1794, 18, 18), (2421, 4229, 30, 0)]


def ramp(i, a, b, fin, fout):
    """Peso do Cycles no frame i (0 = three.js, 1 = Cycles), com transições suaves."""
    if i < a or i > b:
        return 0.0
    w = 1.0
    if fin and i < a + fin:
        w = min(w, (i - a + 1) / (fin + 1))
    if fout and i > b - fout:
        w = min(w, (b - i + 1) / (fout + 1))
    return w * w * (3 - 2 * w)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cams", "threejs", "cycles", "overlay", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--lossless", action="store_true", help="read and assemble PNG frames")
    parser.add_argument("--grade", type=Path)
    args = parser.parse_args()
    cams, tj, cy, ov, out = args.cams, args.threejs, args.cycles, args.overlay, args.output
    ext = "png" if args.lossless else "jpg"
    grades = read_grades(args.grade)
    out.mkdir(parents=True, exist_ok=True)
    frames = json.loads(cams.read_text(encoding="utf-8"))["frames"]
    n = len(frames)

    def three(i):  # frame da gravação three.js para o índice de movimento i
        suffix = "png" if args.lossless else "jpeg"
        with Image.open(tj / f"{HOLD0 + i:05d}.{suffix}") as source:
            return source.convert("RGB")

    def cycles(i):
        f = frames[i]
        with Image.open(cy / f"{f['name']}.{ext}") as source:
            im = grade_at(source.convert("RGB"), f.get("outdoor", 0), grades)
        o = ov / f"{f['name']}.png"
        if args.lossless or o.exists():
            with Image.open(o) as ui:
                im = Image.alpha_composite(im.convert("RGBA"), ui.convert("RGBA")).convert("RGB")
        return im

    def frame(i):
        w = max(ramp(i, *r) for r in RANGES)
        if w <= 0:
            return three(i)
        c = cycles(i)
        return c if w >= 1 else Image.blend(three(i), c, w)

    def path(index):
        return out / f"{index:05d}.{ext}"

    def save(image, target):
        partial = target.with_name(f".{target.stem}.partial{target.suffix}")
        image.save(partial, compress_level=3) if args.lossless else image.save(partial, quality=94)
        partial.replace(target)

    k = 0
    for i in range(n):
        p = path(HOLD0 + i)
        if not p.exists():
            save(frame(i), p)
            k += 1
            if k % 250 == 0:
                print(f"{k} frames montados (índice {i})", flush=True)
    for start, end, source in ((0, HOLD0, path(HOLD0)), (HOLD0 + n, HOLD0 + n + HOLD1, path(HOLD0 + n - 1))):
        for i in range(start, end):
            if not path(i).exists():
                shutil.copyfile(source, path(i))
    print(f"{HOLD0 + n + HOLD1} frames em {out}")


if __name__ == "__main__":
    main()
