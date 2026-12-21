#!/usr/bin/env python3
"""Slice pose sheets shime29-46 into 256x256 transparent frames (Stage 2B).

Reuses the Stage 1 pipeline (process_frames.py): chroma-key green excess +
despill, connected components, uniform scale 0.47 from 512px cells,
256x256 transparent PNGs, anchor alignment, 1px feather.

Differences from Stage 1, driven by these sheets:
- Cats bleed across the 3x3 grid lines (dangling tails, ears), so components
  are assigned to a grid cell by centroid and extracted whole, rather than
  hard-cropping cells (which would crop tails/ears and import neighbours).
- All sizeable components in a cell are kept (e.g. the parcel in 34/35 if it
  ever detaches from the cat), not just the largest.
- Frames 33/36/37/45 come from pose-sheet-fix-shime33-36-37-45.png (2x2,
  512px cells): the first-pass 33 had a drawn edge line through the body and
  was side-on, 36 showed one front leg, 37 gripped at upper-left with a drawn
  line, 45's face slits were chevron-shaped.
- The model drew a thin horizontal "edge" line through shime30/31 despite the
  prompt; strip_edge_line() removes it for those two frames only (vertical
  opening + a measured seat-band clip). All other frames are pure Stage 1.

Anchors (256 canvas): floor frames bottom-aligned centred (128,256);
pull-up 36 centred on x=192 bottom-aligned, 37 clamped inside the canvas
(centre x=192 would overflow the right edge at uniform scale); 43 airborne
centred. Edge-sit 30-33 are bottom-aligned (dangling hind paws/tail tips at
y=256): at uniform scale 0.47 the dangling legs+tail are ~75-85px tall, so
seat-at-y=224 with the dangle fitting above y=256 is geometrically
impossible without shrinking the cat to ~half size. Actual seat rows are
printed (SEAT_FRACTION estimates) for a custom anchor in hanami-pet.json.

Working material only (see ../CHARACTER.md); not published pack content.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
PACK = SRC.parent
OUT = SRC / "frames"
SCALE = 0.47
CANVAS = 256
CELL = 512
MIN_COMPONENT = 1000  # keep parcel-sized pieces, drop whisker fragments

# sheet file -> (cols, rows, frame numbers row-major)
SHEETS = [
    ("pose-sheet-shime29-37.png", 3, 3, list(range(29, 38))),
    ("pose-sheet-shime38-46.png", 3, 3, list(range(38, 47))),
    ("pose-sheet-fix-shime33-36-37-45.png", 2, 2, [33, 36, 37, 45]),
]
FIX_FRAMES = {33, 36, 37, 45}  # taken from the fix sheet, skip in main sheets

FLOOR = {29, 34, 35, 38, 39, 40, 41, 42, 44, 45, 46}
EDGE = {30, 31, 32, 33}
PULLUP = {36, 37}
# Seat row as a fraction of sprite height, eyeballed from the sheets
# (front-paw plant line for 30-32, seat line for 33). Reporting only.
SEAT_FRACTION = {30: 0.66, 31: 0.66, 32: 0.70, 33: 0.58}


def keyed_rgba(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Stage 1 keying: green-excess alpha + despill."""
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~140, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


# Drawn edge-line row band per frame, as offsets from the sprite bbox top,
# measured on pose-sheet-shime29-37.png (30: sheet rows 414-423, top 74;
# 31: sheet rows 415-426, top 73). Only these frames have a drawn line.
EDGE_LINE_BAND = {30: (338, 352), 31: (340, 356)}


def strip_edge_line(mask: np.ndarray, frame: int) -> np.ndarray:
    """Remove the drawn horizontal edge line from shime30/31.

    Vertical opening (11px) deletes thin horizontal structures while keeping
    the cat; the seat-band clip then removes any line stub still overhanging
    the body extent measured just above and below the band.
    """
    opened = ndimage.binary_opening(mask, structure=np.ones((11, 1), bool))
    mask = mask & ndimage.binary_dilation(opened, iterations=3)
    ys, _ = np.where(mask)
    top = ys.min()
    lo, hi = (top + EDGE_LINE_BAND[frame][0], top + EDGE_LINE_BAND[frame][1])

    def extent(y: int):
        xs = np.where(mask[y])[0]
        return xs.min(), xs.max()

    left = min(extent(lo - 18)[0], extent(hi + 22)[0]) - 5
    right = max(extent(lo - 18)[1], extent(hi + 22)[1]) + 5
    mask = mask.copy()
    mask[lo:hi, :left] = False
    mask[lo:hi, right + 1 :] = False
    print(f"    stripped drawn edge line (band rows {lo}-{hi}, clip x {left}-{right})")
    return mask


def extract(rgba: np.ndarray, own: np.ndarray, frame: int) -> Image.Image:
    if frame in EDGE_LINE_BAND:
        own = strip_edge_line(own, frame)
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))  # 1px feather
    img.putalpha(a)
    return img


def place(img: Image.Image, frame: int) -> tuple[Image.Image, str]:
    w, h = round(img.width * SCALE), round(img.height * SCALE)
    note = f"scale {SCALE}"
    if w > CANVAS or h > CANVAS:  # shrink only this frame, minimally
        f = min(CANVAS / w, CANVAS / h)
        w, h = round(w * f), round(h * f)
        note = f"RESCALED to {SCALE * f:.3f} to fit canvas"
    img = img.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if frame in PULLUP:
        x = 192 - w // 2
        if x + w > CANVAS - 4:  # keep cape/tail inside; report the clamp
            x = CANVAS - 4 - w
            note += f", x clamped (centre {x + w // 2}, not 192)"
        y = CANVAS - h
    elif frame == 43:  # airborne, centred vertically
        x, y = (CANVAS - w) // 2, (CANVAS - h) // 2
    else:  # floor + edge-sit: bottom-aligned, centred
        x, y = (CANVAS - w) // 2, CANVAS - h
    canvas.alpha_composite(img, (x, y))
    if frame in EDGE:
        seat_y = y + round(h * SEAT_FRACTION[frame])
        note += f", seat row ~{seat_y} (bottom-aligned; see docstring)"
    return canvas, note


def collect() -> dict[int, Image.Image]:
    sprites: dict[int, Image.Image] = {}
    for filename, cols, rows, frames in SHEETS:
        rgba, mask = keyed_rgba(SRC / filename)
        lab, n = ndimage.label(mask)
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        cells: dict[int, list[int]] = {}
        for label_id in range(1, n + 1):
            if sizes[label_id - 1] < MIN_COMPONENT:
                continue
            cy, cx = ndimage.center_of_mass(mask, lab, label_id)
            col = min(int(cx // CELL), cols - 1)
            row = min(int(cy // CELL), rows - 1)
            cells.setdefault(row * cols + col, []).append(label_id)
        for idx, frame in enumerate(frames):
            if frame in FIX_FRAMES and "fix" not in filename:
                continue
            label_ids = cells.get(idx, [])
            if not label_ids:
                raise SystemExit(f"no component found for shime{frame} in {filename}")
            own = np.isin(lab, label_ids)
            print(f"shime{frame}: {filename} cell {idx}, "
                  f"{len(label_ids)} component(s), "
                  f"sizes {[int(sizes[i - 1]) for i in label_ids]}")
            sprites[frame] = extract(rgba, own, frame)
    return sprites


def contact_sheet(frames: list[int], out_path: Path) -> None:
    label_h = 28
    sheet = Image.new("RGB", (CANVAS * 3, (CANVAS + label_h) * 3), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    for i, frame in enumerate(frames):
        cx, cy = (i % 3) * CANVAS, (i // 3) * (CANVAS + label_h)
        for yy in range(cy, cy + CANVAS, 16):  # checkerboard
            for xx in range(cx, cx + CANVAS, 16):
                if ((xx - cx) // 16 + (yy - cy) // 16) % 2:
                    draw.rectangle([xx, yy, xx + 15, yy + 15], fill=(190, 190, 190))
        img = Image.open(OUT / f"shime{frame}.png")
        sheet.paste(img, (cx, cy), img)
        draw.rectangle([cx, cy + CANVAS, cx + CANVAS - 1, cy + CANVAS + label_h - 1],
                       fill=(30, 30, 30))
        draw.text((cx + 8, cy + CANVAS + 4), f"shime{frame}", fill=(255, 255, 255), font=font)
    sheet.save(out_path)
    print(f"contact sheet: {out_path}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    sprites = collect()
    for frame in range(29, 47):
        out, note = place(sprites[frame], frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame}.png bbox={bbox} size={out.size} {note}")
    contact_sheet(list(range(29, 38)), PACK / "preview-contact-shime29-37.png")
    contact_sheet(list(range(38, 47)), PACK / "preview-contact-shime38-46.png")


if __name__ == "__main__":
    main()
