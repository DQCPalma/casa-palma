"""Prepare graded WebP frames and optional groups of previews for the scroll visit."""
import argparse
import json
from pathlib import Path

from PIL import Image

from compose_cycles import RANGES
from grade_frames import grade_at, read_grades


PREVIEW = {"count": 16, "cols": 4, "width": 512, "height": 288}


def save(image, path, quality):
    temporary = path.with_name(f".{path.stem}.partial{path.suffix}")
    image.save(temporary, quality=quality, method=4)
    temporary.replace(path)


def previews(out, indices):
    folder = out / "previews"
    folder.mkdir(exist_ok=True)
    count, cols, w, h = (PREVIEW[key] for key in ("count", "cols", "width", "height"))
    present = set(indices)
    for group in sorted({index // count for index in indices}):
        target = folder / f"{group:05d}.webp"
        if target.exists():
            continue
        atlas = Image.new("RGB", (w * cols, h * (count // cols)))
        for offset in range(count):
            index = group * count + offset
            if index not in present:
                continue
            with Image.open(out / f"{index:05d}.webp") as source:
                atlas.paste(source.resize((w, h), Image.Resampling.LANCZOS), ((offset % cols) * w, (offset // cols) * h))
        save(atlas, target, 66)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("cams", "cycles", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--quality", type=int, default=82)
    parser.add_argument("--size", default="1600x900")
    parser.add_argument("--png", action="store_true")
    parser.add_argument("--grade", type=Path)
    parser.add_argument("--previews", action="store_true")
    args = parser.parse_args()
    if args.previews and args.step != 1:
        parser.error("--previews requires --step 1")
    size = tuple(map(int, args.size.split("x")))
    frames = json.loads(args.cams.read_text(encoding="utf-8"))["frames"]
    grades = read_grades(args.grade)
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    indices = [i for a, b, _, _ in RANGES for i in range(a, b + 1) if i % args.step == 0]
    ext = "png" if args.png else "jpg"
    for index in indices:
        target = out / f"{index:05d}.webp"
        if target.exists():
            continue
        frame = frames[index]
        source = args.cycles / f"{frame['name']}.{ext}"
        if not args.previews and not source.exists():
            continue
        with Image.open(source) as image:
            graded = grade_at(image.convert("RGB"), frame.get("outdoor", 0), grades)
        save(graded.resize(size, Image.Resampling.LANCZOS), target, args.quality)
        if index % 250 == 0:
            print(f"WebP {index}", flush=True)
    manifest = {"n": len(frames), "step": args.step, "ext": "webp", "ranges": RANGES}
    if args.previews:
        previews(out, indices)
        manifest["previews"] = PREVIEW
    (out / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    print(f"{len(list(out.glob('*.webp')))} WebP em {out}")


if __name__ == "__main__":
    main()
