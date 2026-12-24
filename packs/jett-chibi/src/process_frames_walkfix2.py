#!/usr/bin/env python3
"""Walk-phase fix (walkfix2): replace shime2/shime3 only.

Audit found the old 2/3 near-identical same phase (near arm back, far arm
forward, same stride). New matched pair, contralateral swing, far limbs
darker shaded: shime2 near leg + far arm forward, far leg + near arm back
(sash up); shime3 opposite (sash down). Sources
src/pose-fix-walk-shime{2,3}.webp, green key + despill as in
process_frames.py. Scaled to shime1 visible height (209px), centred
x=128, baseline y=256. Old frames backed up as
src/frames/shime{2,3}-pre-walkfix2.png.
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
CANVAS = 256
TARGET_H = 209  # shime1 visible height


def keyed(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - excess) / 65.0, 0.0, 1.0)
    g_despill = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despill, b, alpha * 255.0]).astype(np.uint8)
    return rgba, excess < 60


def extract(rgba, mask):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    own = lab == (int(np.argmax(sizes)) + 1)
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    return img.crop(bbox)


def despill(img):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def main():
    for frame in (2, 3):
        backup = FRAMES / f"shime{frame}-pre-walkfix2.png"
        if not backup.exists():
            shutil.copy2(FRAMES / f"shime{frame}.png", backup)
        rgba, mask = keyed(SRC / f"pose-fix-walk-shime{frame}.webp")
        raw = extract(rgba, mask)
        w = round(raw.width * TARGET_H / raw.height)
        if w > 250:
            w = 250
        img = despill(raw.resize((w, TARGET_H), Image.LANCZOS))
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        canvas.alpha_composite(img, (round(128 - w / 2), CANVAS - TARGET_H))
        canvas.save(FRAMES / f"shime{frame}.png")
        print(f"shime{frame}: raw={raw.size} w={w} "
              f"bbox={canvas.getchannel('A').getbbox()}")


if __name__ == "__main__":
    main()
