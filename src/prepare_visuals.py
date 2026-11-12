"""Prepare web images: resize, crop and compress the supplied artwork.

Originals live in web/art-originals/ and are never modified.
Outputs go to web/src/assets/visuals/ (WebP, plus PNG for logo/favicon/grain).

Run from the repo root:  python -m src.prepare_visuals
"""

from __future__ import annotations

import io
import random
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = ROOT / "web" / "art-originals"
OUT = ROOT / "web" / "src" / "assets" / "visuals"
COMPARE = ORIGINALS / "compare"
PREVIEWS = ORIGINALS / "crop-previews"

MAX_KB = 120


@dataclass
class Job:
    slot: str
    source: str
    out_name: str
    width: int
    square: bool = False
    format: str = "WEBP"


JOBS = [
    Job("welcome-hero", "welcome-hero.png", "welcome-hero.webp", 1000),
    Job("course-home", "course-home.png", "course-home.webp", 1000),
    Job("module-1-cover", "module-1-cover.png", "module-1-cover.webp", 800, square=True),
    Job("module-2-cover", "module-2-cover.png", "module-2-cover.webp", 800, square=True),
    Job("module-3-cover", "module-3-cover.png", "module-3-cover.webp", 800, square=True),
    Job("not-available", "not-available.png", "not-available.webp", 600),
]


def kb(path: Path) -> float:
    return path.stat().st_size / 1024


def crop_box(image: Image.Image, square: bool) -> tuple[int, int, int, int] | None:
    """Centre square: side = smaller dimension, remove half the excess each side."""
    if not square:
        return None
    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    return left, top, left + side, top + side


def webp_within_budget(image: Image.Image, max_kb: int) -> tuple[bytes, int]:
    """Highest quality whose encoded size stays under max_kb."""
    for quality in range(90, 59, -2):
        buffer = io.BytesIO()
        image.save(buffer, "WEBP", quality=quality, method=6)
        data = buffer.getvalue()
        if len(data) <= max_kb * 1024:
            return data, quality
    buffer = io.BytesIO()
    image.save(buffer, "WEBP", quality=55, method=6)
    return buffer.getvalue(), 55


def check_originals() -> None:
    names = sorted({job.source for job in JOBS} | {"logo.png"})
    missing = [name for name in names if not (ORIGINALS / name).is_file()]
    if missing:
        for name in missing:
            print(f"MISSING original: {ORIGINALS / name}")
        sys.exit(1)


def prepare_covers() -> list[tuple[str, str, str, float]]:
    rows = []
    for job in JOBS:
        image = Image.open(ORIGINALS / job.source).convert("RGB")
        original_size = image.size
        box = crop_box(image, job.square)
        note = "no crop (already square)"
        if box:
            image = image.crop(box)
            note = f"crop x {box[0]}..{box[2]}, y {box[1]}..{box[3]}"
        target = (job.width, job.width) if job.square else (
            job.width,
            round(image.height * job.width / image.width),
        )
        image = image.resize(target, Image.LANCZOS)
        data, quality = webp_within_budget(image, MAX_KB)
        path = OUT / job.out_name
        path.write_bytes(data)
        rows.append((job.slot, f"{original_size[0]}x{original_size[1]}", note, kb(path)))

        if job.square:
            PREVIEWS.mkdir(parents=True, exist_ok=True)
            image.save(PREVIEWS / f"{job.slot}-preview.png")
        print(f"{job.slot:16} {original_size[0]}x{original_size[1]:<5} -> "
              f"{target[0]}x{target[1]:<5} q{quality}  {kb(path):6.1f} KB  ({note})")
    return rows


def prepare_logo() -> None:
    logo = Image.open(ORIGINALS / "logo.png").convert("RGB")
    alpha = Image.open(ORIGINALS / "logo.png").getextrema()[-1]
    print(f"\nlogo source alpha range: {alpha} (opaque; transparent PNG cannot be made "
          f"without cutting out the painting)")

    big = logo.resize((512, 512), Image.LANCZOS)
    COMPARE.mkdir(parents=True, exist_ok=True)
    true_colour = COMPARE / "logo-512-truecolor.png"
    big.save(true_colour, "PNG", optimize=True)

    palette = big.convert("P", palette=Image.ADAPTIVE, colors=256,
                         dither=Image.FLOYDSTEINBERG)
    used = OUT / "logo.png"
    palette.save(used, "PNG", optimize=True)

    topbar = logo.resize((96, 96), Image.LANCZOS).convert(
        "P", palette=Image.ADAPTIVE, colors=256, dither=Image.FLOYDSTEINBERG)
    topbar_path = OUT / "logo-topbar.png"
    topbar.save(topbar_path, "PNG", optimize=True)

    favicon = logo.resize((64, 64), Image.LANCZOS).convert(
        "P", palette=Image.ADAPTIVE, colors=256, dither=Image.FLOYDSTEINBERG)
    favicon_path = OUT / "favicon.png"
    favicon.save(favicon_path, "PNG", optimize=True)

    print(f"{'logo (palette)':16} 512x512      {kb(used):6.1f} KB")
    print(f"{'logo (true colour)':16} 512x512      {kb(true_colour):6.1f} KB  "
          f"(comparison only, in web/art-originals/compare/)")
    print(f"{'logo-topbar':16} 96x96        {kb(topbar_path):6.1f} KB")
    print(f"{'favicon':16} 64x64        {kb(favicon_path):6.1f} KB")


def prepare_grain() -> None:
    """Sparse 96x96 alpha noise tile. Kept under 5 KB."""
    random.seed(7)
    tile = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    pixels = tile.load()
    for _ in range(240):
        x = random.randrange(96)
        y = random.randrange(96)
        shade = random.choice([(255, 245, 220), (6, 22, 38), (226, 196, 133)])
        pixels[x, y] = (*shade, random.randrange(8, 22))
    path = OUT / "grain.png"
    tile.save(path, "PNG", optimize=True)
    print(f"{'grain':16} 96x96        {kb(path):6.1f} KB  (sparse tile, "
          f"{'OK' if kb(path) < 5 else 'TOO BIG'})")


def main() -> None:
    if not OUT.is_dir():
        print(f"Output folder missing: {OUT}")
        sys.exit(1)
    check_originals()
    print(f"Originals: {ORIGINALS}")
    print(f"Outputs:   {OUT}\n")
    prepare_covers()
    prepare_logo()
    prepare_grain()
    total = sum(kb(path) for path in OUT.iterdir() if path.is_file())
    print(f"\nTotal in {OUT}: {total:.1f} KB")


if __name__ == "__main__":
    main()
