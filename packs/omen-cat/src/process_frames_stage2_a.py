#!/usr/bin/env python3
"""Slice pose sheets shime11-19 and shime20-28 into 256x256 transparent frames.

Reuses the Stage 1 pipeline (process_frames.py): chroma-key by green excess,
despill, 1px feather, uniform scale 0.47 from 512px cells.

Cats occasionally cross their 3x3 cell boundary (cape/tail tips), so instead
of hard-cropping cells (which would crop cape/tail or include a neighbour),
connected components are assigned to a frame by the cell containing their
centroid. All sizeable components in a cell are kept (wool ball + strand in
shime11/26), not just the largest.

Anchors (256 canvas):
- floor 11,18,19,20,21,26,27,28: bottom-aligned, centred x (anchor 128,256)
- wall 12-16: bottom-aligned, gripping front paws toward the left side
- airborne 17,22: centred vertically
- ceiling 23-25: front-paw grip line at y=8, grip centred x=128. These
  cats are ~600px tall in-sheet (fully stretched dangling), so the classic
  grip anchor y=96 would shrink them to ~57% size; instead they are shrunk
  minimally to fit below y=8 (scale ~0.41, ~87% size) and the pack's
  hanami-pet.json declares the custom ceiling anchor (128,8).
Any other frame that would overflow 256 is likewise shrunk minimally.

Single-pose fix sheet: pose-fix-shime19-26.png (1024x512, two 512px cells)
overrides shime19 (left, land-recover crouch) and shime26 (right, sit
looking up), whose sheet poses read as a plain sit / not looking up. Same
512px cells, so the same 0.47 scale applies.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.47
CANVAS = 256
CELL = 512
MIN_COMPONENT = 150  # px in sheet space; keeps wool strand, drops speckle

SHEETS = [("pose-sheet-shime11-19.png", 11), ("pose-sheet-shime20-28.png", 20)]
FLOOR = {11, 18, 19, 20, 21, 26, 27, 28}
WALL = {12, 13, 14, 15, 16}
AIRBORNE = {17, 22}
CEILING = {23, 24, 25}
CEILING_GRIP_Y = 8  # custom anchor, declared in hanami-pet.json


def keyed_rgba(path: Path) -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def extract(rgba: np.ndarray, keep_mask: np.ndarray) -> Image.Image:
    """Crop to keep_mask bbox, zero alpha outside a 2px dilation, feather."""
    keep = ndimage.binary_dilation(keep_mask, iterations=2)
    ys, xs = np.where(keep_mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    return img


def sheet_frames(path: Path, first: int) -> dict[int, Image.Image]:
    rgba, mask = keyed_rgba(path)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    per_frame: dict[int, np.ndarray] = {}
    for label_id in range(1, n + 1):
        if sizes[label_id - 1] < MIN_COMPONENT:
            continue
        cy, cx = cents[label_id - 1]
        frame = first + int(cy // CELL) * 3 + int(cx // CELL)
        own = lab == label_id
        per_frame[frame] = own if frame not in per_frame else per_frame[frame] | own
    return {f: extract(rgba, m) for f, m in sorted(per_frame.items())}


def fix_frames() -> dict[int, Image.Image]:
    """shime19 (left cell) and shime26 (right cell) from the fix sheet."""
    path = SRC / "pose-fix-shime19-26.png"
    if not path.exists():
        return {}
    rgba, mask = keyed_rgba(path)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    per_frame: dict[int, np.ndarray] = {}
    for label_id in range(1, n + 1):
        if sizes[label_id - 1] < MIN_COMPONENT:
            continue
        frame = 19 if cents[label_id - 1][1] < CELL else 26
        own = lab == label_id
        per_frame[frame] = own if frame not in per_frame else per_frame[frame] | own
    return {f: extract(rgba, m) for f, m in sorted(per_frame.items())}


def place(img: Image.Image, frame: int, scale: float) -> tuple[Image.Image, float]:
    """Scale and anchor-place one frame; return (canvas, scale actually used)."""
    # Minimal shrink so the frame fits its anchor region of the canvas.
    max_h = CANVAS - CEILING_GRIP_Y if frame in CEILING else CANVAS
    fit = min(scale, CANVAS / img.width, max_h / img.height)
    if fit < scale:
        print(f"shime{frame}: rescaled {scale:.3f} -> {fit:.3f} "
              f"(raw {img.width}x{img.height})")
    w, h = max(1, round(img.width * fit)), max(1, round(img.height * fit))
    img = img.resize((w, h), Image.LANCZOS)

    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if frame in CEILING:
        # Grip = topmost opaque row (front paw tips); centre grip on x=128.
        a = np.asarray(img.getchannel("A"))
        ys, xs = np.where(a > 40)
        grip_x = float(xs[ys <= ys.min() + 2].mean())
        x = round(128 - grip_x)
        x = min(max(x, 0), CANVAS - w)
        y = CEILING_GRIP_Y
    elif frame in WALL:
        # Bottom-aligned; shift left so gripping paws sit toward the left
        # edge (wall side), keeping the whole cat on canvas.
        x = min(8, CANVAS - w)
        y = CANVAS - h
    elif frame in AIRBORNE:
        x = (CANVAS - w) // 2
        y = (CANVAS - h) // 2
    else:  # floor
        x = (CANVAS - w) // 2
        y = CANVAS - h
    canvas.alpha_composite(img, (x, y))
    return canvas, fit


def main() -> None:
    OUT.mkdir(exist_ok=True)
    frames: dict[int, tuple[Image.Image, float]] = {}
    for sheet, first in SHEETS:
        for frame, img in sheet_frames(SRC / sheet, first).items():
            frames[frame] = (img, SCALE)
    for frame, fix in fix_frames().items():
        scale = SCALE
        if frame == 26:
            # Fix-sheet cat sits smaller in its cell (368px tall vs shime11's
            # 469px for the same front sit); calibrate to shime11's raw
            # height so the cat keeps one size across frames.
            scale = SCALE * frames[11][0].height / fix.height
        print(f"shime{frame}: using fix sheet pose-fix-shime19-26.png "
              f"(raw {fix.width}x{fix.height}, scale {scale:.3f})")
        frames[frame] = (fix, scale)
    for frame in range(11, 29):
        img, scale = frames[frame]
        out, used = place(img, frame, scale)
        out.save(OUT / f"shime{frame}.png")
        print(f"shime{frame}.png bbox={out.getchannel('A').getbbox()} "
              f"scale={used:.3f} size={out.size}")


if __name__ == "__main__":
    main()
