#!/usr/bin/env python3
"""Fix frames 24-25 (ceiling) and 30-33 (windowsill sit), 2026-12-21.

Owner feedback: ceiling 24/25 were weird (one-arm / diagonal) and the
front-facing edge-sit dangle read weird on top of a window. Replacements:
- 24/25: both front paws gripping overhead, body hanging straight down,
  hind legs/tail sway phases, coherent with shime23. Grip anchor (128,8).
- 30-33: side-profile windowsill sit facing left, haunches + front paws on
  the (invisible) edge, tail hanging down over the edge. Custom seat anchor
  declared in hanami-pet.json (see build_pack.py).

Sheets: pose-fix-shime24-25.webp (1024x512, two 512 cells),
pose-fix-shime30-33.webp (1024x1024, 2x2 512 cells; tails cross cell
boundaries, so components are assigned by centroid quadrant).
Reuses chroma-key/despill/extract from process_frames_stage2_a.
Old frames are backed up in src/frames-v1/.
"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from process_frames_stage2_a import extract, keyed_rgba

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
CELL = 512
MIN_COMPONENT = 150

CEILING_GRIP_Y = 8
# Windowsill: scale so the seated cat matches sit-frame size while the
# hanging tail still fits below the seat line.
SILL_SCALE = 0.47
SILL_SEAT_Y = 188  # declared as sitDangle anchorY in hanami-pet.json
# Seat line (haunches/front-paw bottom) as a fraction of each raw frame's
# height, measured on the sheet: tail+cape hang below it.
SILL_SEAT_FRAC = {30: 0.72, 31: 0.72, 32: 0.70, 33: 0.71}


def components(path: Path, cols: int, rows: int) -> dict[int, Image.Image]:
    """Extract one cat per cell, assigned by component centroid."""
    rgba, mask = keyed_rgba(path)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    per_cell: dict[int, np.ndarray] = {}
    for label_id in range(1, n + 1):
        if sizes[label_id - 1] < MIN_COMPONENT:
            continue
        cy, cx = cents[label_id - 1]
        cell = int(cy // CELL) * cols + int(cx // CELL)
        own = lab == label_id
        per_cell[cell] = own if cell not in per_cell else per_cell[cell] | own
    assert len(per_cell) == cols * rows, (path, sorted(per_cell))
    return {c: extract(rgba, m) for c, m in sorted(per_cell.items())}


def place_ceiling(img: Image.Image, frame: int) -> Image.Image:
    # Fill from grip line y=8 to near canvas bottom, like shime23 (bbox
    # height 248). Grip = topmost opaque row, centred on x=128.
    scale = (CANVAS - CEILING_GRIP_Y) / img.height
    scale = min(scale, CANVAS / img.width)
    w, h = round(img.width * scale), round(img.height * scale)
    img = img.resize((w, h), Image.LANCZOS)
    a = np.asarray(img.getchannel("A"))
    ys, xs = np.where(a > 40)
    grip_x = float(xs[ys <= ys.min() + 2].mean())
    x = min(max(round(128 - grip_x), 0), CANVAS - w)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(img, (x, CEILING_GRIP_Y))
    print(f"shime{frame}: ceiling scale={scale:.3f} bbox="
          f"{canvas.getchannel('A').getbbox()}")
    return canvas


def place_sill(img: Image.Image, frame: int) -> Image.Image:
    w, h = round(img.width * SILL_SCALE), round(img.height * SILL_SCALE)
    img = img.resize((w, h), Image.LANCZOS)
    seat_offset = round(h * SILL_SEAT_FRAC[frame])
    y = SILL_SEAT_Y - seat_offset
    # Centre the seated body (not the tail) roughly on x=128: shift left a
    # little since cape+tail extend right.
    x = round(128 - w * 0.46)
    x = min(max(x, 0), CANVAS - w)
    y = min(max(y, 0), CANVAS - h)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(img, (x, y))
    print(f"shime{frame}: sill scale={SILL_SCALE} seat_y={y + seat_offset} "
          f"bbox={canvas.getchannel('A').getbbox()}")
    return canvas


def main() -> None:
    ceiling = components(SRC / "pose-fix-shime24-25.webp", cols=2, rows=1)
    for cell, frame in ((0, 24), (1, 25)):
        place_ceiling(ceiling[cell], frame).save(OUT / f"shime{frame}.png")
    sill = components(SRC / "pose-fix-shime30-33.webp", cols=2, rows=2)
    for cell, frame in ((0, 30), (1, 31), (2, 32), (3, 33)):
        place_sill(sill[cell], frame).save(OUT / f"shime{frame}.png")


if __name__ == "__main__":
    main()
