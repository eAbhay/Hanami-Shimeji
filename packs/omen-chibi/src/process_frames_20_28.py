#!/usr/bin/env python3
"""Slice pose-sheet-shime20-28.webp into 256x256 transparent frames 20-28.

Reuses the Stage 1 pipeline (process_frames.py): chroma-key the flat green
background, despill, isolate the 9 chibis as connected components, scale
every frame by ONE uniform factor, align per pose group. Working material
only (see ../CHARACTER.md); not published pack content.

Scale: 0.3765 for all nine frames. The ceiling hang (shime23, 651px in
sheet) lands at ~245px tall; the longest ceiling phase (shime24, 658px)
at ~248px, so top-aligned at y=8 it ends exactly at the canvas bottom.
Sits land ~171-187px. Shime25 is mirrored horizontally so its leg/cape
swing opposes shime24 (the sheet generated both swinging the same way).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.3765
CANVAS = 256
FRAMES = list(range(20, 29))
FLOOR = {20, 21, 26, 27, 28}   # bottom=256, centred
CEILING = {23, 24, 25}          # top bbox y=8, centred x (grip 128,8)
# 22 jump: centred x, bbox bottom ~225


def keyed_rgba() -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / "pose-sheet-shime20-28.webp").convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~140, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    # Despill: cap green at the stronger of red/blue (+small allowance).
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def components(mask: np.ndarray):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    top = list(np.argsort(sizes)[::-1][:9] + 1)  # label ids of the 9 chibis
    cents = ndimage.center_of_mass(mask, lab, top)
    # Sheet is 2048x2048, 3 cols x 3 rows; row split every ~683px.
    order = sorted(range(9), key=lambda i: (int(cents[i][0] // 683), cents[i][1]))
    return lab, [top[i] for i in order]


def extract(rgba: np.ndarray, lab: np.ndarray, label_id: int) -> Image.Image:
    own = lab == label_id
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    # Feather the keyed edge by 1px to remove green fringe.
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    return img


def place(img: Image.Image, frame: int) -> Image.Image:
    if frame == 25:
        # Mirror so legs/cape swing opposite shime24.
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    w, h = round(img.width * SCALE), round(img.height * SCALE)
    img = img.resize((w, h), Image.LANCZOS)
    # Resize resampling can reintroduce green overshoot; despill again.
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x = (CANVAS - img.width) // 2
    if frame in FLOOR:
        y = CANVAS - img.height
    elif frame in CEILING:
        y = 8
    else:  # 22 jump, airborne
        y = 225 - img.height
    canvas.alpha_composite(img, (x, y))
    return canvas


def green_fringe(img: Image.Image) -> int:
    """Visible pixels whose green exceeds max(r,b) by more than the despill cap."""
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 18)).sum())


def contact_sheet() -> None:
    label_h = 26
    cols, rows = 3, 3
    sheet = Image.new("RGB", (cols * CANVAS, rows * (CANVAS + label_h)),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    names = {20: "creep", 21: "sprawl sleep", 22: "jump",
             23: "ceiling hang", 24: "ceiling climb A", 25: "ceiling climb B",
             26: "sit look up", 27: "sit grumpy", 28: "sit leg-swing"}
    for i, frame in enumerate(FRAMES):
        x, y = (i % cols) * CANVAS, (i // cols) * (CANVAS + label_h)
        for cy in range(0, CANVAS, 16):
            for cx in range(0, CANVAS, 16):
                if (cx // 16 + cy // 16) % 2:
                    d.rectangle([x + cx, y + cy, x + cx + 15, y + cy + 15],
                                fill=(204, 204, 204))
        img = Image.open(OUT / f"shime{frame}.png")
        sheet.paste(img, (x, y), img)
        d.rectangle([x, y + CANVAS, x + CANVAS - 1, y + CANVAS + label_h - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, y + CANVAS + 4), f"shime{frame} {names[frame]}",
               fill=(255, 255, 255), font=font)
    out = SRC.parent / "preview-contact-shime20-28.png"
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    lab, label_ids = components(mask)
    print(f"uniform SCALE={SCALE}")
    for frame, label_id in zip(FRAMES, label_ids):
        raw = extract(rgba, lab, label_id)
        out = place(raw, frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame}.png sheet={raw.width}x{raw.height} "
              f"bbox={bbox} w={bbox[2]-bbox[0]} h={bbox[3]-bbox[1]} "
              f"fringe={green_fringe(out)}")
    contact_sheet()


if __name__ == "__main__":
    main()
