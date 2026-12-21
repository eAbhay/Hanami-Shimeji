#!/usr/bin/env python3
"""Slice pose-sheet-shime1-10.webp into 256x256 transparent frames.

Chroma-keys the flat green background, isolates the 10 cats as connected
components, scales every frame by one uniform factor, and aligns anchors
per pose group (floor frames bottom-aligned, hanging frames grip-aligned).
Swing frames 7-10 get a small pendulum rotation around the grip point so
the four phases read as one swing arc. Working material only (see
../CHARACTER.md); not published pack content.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.47
CANVAS = 256
# PIL rotate() is counter-clockwise; a hanging body rotated CCW swings right.
SWING_ROTATION = {7: -10.0, 8: -3.5, 9: 3.5, 10: 10.0}


def keyed_rgba() -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / "pose-sheet-shime1-10.webp").convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~140, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    # Despill: cap green at the stronger of red/blue (+small allowance).
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def components(mask: np.ndarray) -> list[int]:
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    top = list(np.argsort(sizes)[::-1][:10] + 1)  # label ids of the 10 cats
    cents = ndimage.center_of_mass(mask, lab, top)
    order = sorted(range(10), key=lambda i: (cents[i][0] > 512, cents[i][1]))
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
    w, h = round(img.width * SCALE), round(img.height * SCALE)
    img = img.resize((w, h), Image.LANCZOS)
    if frame in SWING_ROTATION:
        # Grip point: topmost opaque pixel (the scruff/cape knot).
        a = np.asarray(img.getchannel("A"))
        ys, xs = np.where(a > 40)
        grip = (float(xs[ys.argmin()]), float(ys.min()))
        big = Image.new("RGBA", (CANVAS * 2, CANVAS * 2), (0, 0, 0, 0))
        big.alpha_composite(img, (CANVAS - round(grip[0]), CANVAS - round(grip[1])))
        big = big.rotate(SWING_ROTATION[frame], resample=Image.BICUBIC,
                         center=(CANVAS, CANVAS))
        img = big.crop(big.getchannel("A").getbbox())
        if img.width > 248:  # keep cape/tail inside the canvas
            f = 248 / img.width
            img = img.resize((248, round(img.height * f)), Image.LANCZOS)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x = (CANVAS - img.width) // 2
    if frame in (1, 2, 3):        # floor anchor 128,256
        y = CANVAS - img.height
    elif frame == 4:              # falling: centred
        y = (CANVAS - img.height) // 2
    else:                         # held/swinging: grip near top, consistent
        y = 16
    canvas.alpha_composite(img, (x, y))
    return canvas


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    lab, label_ids = components(mask)
    for frame, label_id in enumerate(label_ids, start=1):
        out = place(extract(rgba, lab, label_id), frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame}.png bbox={bbox} size={out.size}")


if __name__ == "__main__":
    main()
