"""Extract planar material samples from the user's Vizmaker references.

Pass the directory of original JPEGs and an output directory outside the project.
The quadrilaterals are in source pixels, starting at the upper left and proceeding
down the left edge. They are appearance samples rather than physical measurements.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps, ImageStat


SAMPLES = {
    "terrace_floor": ("4c244a7a", ((315, 555), (369, 579), (476, 550), (431, 529))),
    "travertine": ("88fa2289", ((1019, 365), (1010, 522), (1185, 587), (1219, 376))),
    "living_sofa": ("db3e5c91", ((210, 611), (124, 661), (231, 685), (320, 620))),
    "outdoor_fabric": ("321bf46d", ((851, 479), (832, 644), (1140, 697), (1169, 485))),
    "dining_oak": ("4c244a7a", ((982, 694), (925, 740), (1049, 763), (1092, 719))),
}
SIZE = 384


def rectify(image, quad):
    """Map a square onto the sample with a projective transform."""
    p0, p1, p2, p3 = quad
    dx1, dx2 = p3[0] - p2[0], p1[0] - p2[0]
    dy1, dy2 = p3[1] - p2[1], p1[1] - p2[1]
    dx3, dy3 = p0[0] - p3[0] + p2[0] - p1[0], p0[1] - p3[1] + p2[1] - p1[1]
    determinant = dx1 * dy2 - dy1 * dx2
    g = (dx3 * dy2 - dy3 * dx2) / determinant
    h = (dx1 * dy3 - dy1 * dx3) / determinant
    coefficients = (
        (p3[0] * (1 + g) - p0[0]) / SIZE, (p1[0] * (1 + h) - p0[0]) / SIZE, p0[0],
        (p3[1] * (1 + g) - p0[1]) / SIZE, (p1[1] * (1 + h) - p0[1]) / SIZE, p0[1],
        g / SIZE, h / SIZE,
    )
    return image.transform((SIZE, SIZE), Image.Transform.PERSPECTIVE, coefficients, Image.Resampling.BICUBIC)


def flatten(sample, strength):
    low = sample.filter(ImageFilter.GaussianBlur(30))
    means = ImageStat.Stat(sample).mean
    channels = []
    for source, average, mean in zip(sample.split(), low.split(), means):
        pixels = [max(0, min(255, round(value + (mean - local) * strength)))
                  for value, local in zip(source.tobytes(), average.tobytes())]
        channel = Image.new("L", sample.size)
        channel.putdata(pixels)
        channels.append(channel)
    return Image.merge("RGB", channels)


def mirrored_tile(sample):
    tile = Image.new(sample.mode, (2 * SIZE, 2 * SIZE))
    tile.paste(sample, (0, 0))
    tile.paste(ImageOps.mirror(sample), (SIZE, 0))
    tile.paste(ImageOps.flip(sample), (0, SIZE))
    tile.paste(ImageOps.flip(ImageOps.mirror(sample)), (SIZE, SIZE))
    return tile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, (suffix, quad) in SAMPLES.items():
        sources = list(args.sources.rglob(f"*{suffix}.jpg"))
        if len(sources) != 1:
            raise ValueError(f"Expected one source for {name}, found {len(sources)}")
        source = sources[0]
        with Image.open(source) as image:
            sample = rectify(image.convert("RGB"), quad)
        colour = flatten(sample, 0.9)
        if name == "terrace_floor":
            colour = ImageEnhance.Contrast(colour).enhance(1.85)
        elif name == "living_sofa":
            colour = ImageEnhance.Contrast(colour).enhance(1.35)
        grey = colour.convert("L")
        relief = ImageChops.subtract(grey, grey.filter(ImageFilter.GaussianBlur(7)), scale=0.55, offset=128)
        mirrored_tile(colour).save(args.output / f"{name}-colour.png")
        mirrored_tile(relief).save(args.output / f"{name}-relief.png")
        manifest[name] = {"source": source.name, "quad": quad, "rgb_mean": ImageStat.Stat(colour).mean}
    leaves = next(args.sources.rglob("*9a028cb1.jpg"))
    crop = (1120, 110, 1320, 545)
    with Image.open(leaves) as image:
        pixels = image.convert("RGB").crop(crop).tobytes()
    greens = sorted((sum(rgb), rgb) for rgb in zip(pixels[::3], pixels[1::3], pixels[2::3])
                    if rgb[1] > rgb[0] and rgb[1] - rgb[2] >= 13)
    manifest["foliage"] = {"source": leaves.name, "crop": crop,
                           "palette": [greens[round(q * (len(greens) - 1))][1] for q in (0.20, 0.78)]}
    (args.output / "sources.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
