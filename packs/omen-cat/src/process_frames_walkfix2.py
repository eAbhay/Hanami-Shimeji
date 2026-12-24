#!/usr/bin/env python3
"""Walk-phase fix (walkfix2): replace shime2/shime3 only.

Source: src/pose-fix-walk-shime2-3.webp — two-panel green-screen sheet,
left panel = shime2 (front-near + back-far forward, front-far + back-near
back), right panel = shime3 (opposite diagonal). Green key + despill as
in the pack's existing process_frames pipeline. Each frame is scaled to
shime1's visible height, centred on shime1's bbox centre-x, feet on the
y=256 baseline; width squeezed only if it would exceed 250px. Old frames
backed up as src/frames/shime{2,3}-pre-walkfix2.png (not overwritten).
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
CANVAS = 256


def keyed(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - excess) / 65.0, 0.0, 1.0)
    g_despill = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despill, b, alpha * 255.0]).astype(np.uint8)
    return rgba, excess < 60


def extract(rgba, mask, half):
    """Largest component in the given half (0=left, 1=right)."""
    w = mask.shape[1] // 2
    sub = mask[:, half * w:(half + 1) * w]
    lab, n = ndimage.label(sub)
    sizes = ndimage.sum(sub, lab, range(1, n + 1))
    own = lab == (int(np.argmax(sizes)) + 1)
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, half * w + x0:half * w + x1].copy()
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
    stand = Image.open(FRAMES / "shime1.png").convert("RGBA")
    sb = stand.getchannel("A").getbbox()
    target_h = sb[3] - sb[1]
    centre_x = (sb[0] + sb[2]) / 2
    print(f"shime1 bbox={sb} target_h={target_h} centre_x={centre_x}")
    rgba, mask = keyed(SRC / "pose-fix-walk-shime2-3.webp")
    for frame, half in ((2, 0), (3, 1)):
        backup = FRAMES / f"shime{frame}-pre-walkfix2.png"
        if not backup.exists():
            shutil.copy2(FRAMES / f"shime{frame}.png", backup)
        raw = extract(rgba, mask, half)
        scale = target_h / raw.height
        w, h = round(raw.width * scale), target_h
        if w > 250:  # keep height exact; squeeze width just enough to fit
            print(f"shime{frame}: width {w} -> 250 (squeeze)")
            w = 250
        img = despill(raw.resize((w, h), Image.LANCZOS))
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        x = round(centre_x - w / 2)
        x = max(0, min(x, CANVAS - w))
        canvas.alpha_composite(img, (x, CANVAS - h))
        canvas.save(FRAMES / f"shime{frame}.png")
        print(f"shime{frame}: raw={raw.size} placed=({x},{CANVAS - h}) "
              f"bbox={canvas.getchannel('A').getbbox()}")


if __name__ == "__main__":
    main()
