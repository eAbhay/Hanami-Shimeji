#!/usr/bin/env python3
"""Walk-phase fix (walkfix2): replace shime2/shime3 only.

Audit found the old 2/3 near-identical same phase (near arm back, far arm
forward, same stride). New matched pair, contralateral swing, far limbs
darker shaded: shime2 near leg + far arm forward, far leg + near arm back;
shime3 opposite. Sources src/pose-fix-walk-shime{2,3}.webp (magenta
screen; Gekko alone, no pet). Magenta key + despill as in
process_frames.py / process_revision.py. Body scaled to shime1 visible
height (209px), centred x=128, baseline y=256. Wingman hop composited at
the process_revision.py walk placements (2: centre 54, bottom 254;
3: centre 46, bottom 243, -6deg airborne). Gekko-only body also written
to src/frames-base/ so a process_revision.py re-run keeps the fix.
Old frames backed up as src/frames/shime{2,3}-pre-walkfix2.png.
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
BASE = SRC / "frames-base"
CANVAS = 256
TARGET_H = 209  # shime1 visible height
WINGMAN = {2: (54, 254, 50, 0), 3: (46, 243, 50, -6)}  # cx, bottom, h, rot


def keyed(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = np.minimum(r, b) - g
    alpha = np.clip((115.0 - excess) / 65.0, 0.0, 1.0)
    sub = np.maximum(0.0, excess - 25.0) * 0.9
    rgba = np.dstack([r - sub, g, b - sub, alpha * 255.0]).clip(0, 255)
    return rgba.astype(np.uint8), excess < 75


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
    excess = np.minimum(arr[:, :, 0], arr[:, :, 2]) - arr[:, :, 1]
    sub = (np.maximum(0, excess - 25) * 9 // 10).astype(np.int16)
    arr[:, :, 0] -= sub
    arr[:, :, 2] -= sub
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")


def main():
    hop = Image.open(SRC / "pet-sprites" / "hop.png").convert("RGBA")
    for frame in (2, 3):
        backup = FRAMES / f"shime{frame}-pre-walkfix2.png"
        if not backup.exists():
            shutil.copy2(FRAMES / f"shime{frame}.png", backup)
        rgba, mask = keyed(SRC / f"pose-fix-walk-shime{frame}.webp")
        raw = extract(rgba, mask)
        w = round(raw.width * TARGET_H / raw.height)
        img = despill(raw.resize((w, TARGET_H), Image.LANCZOS))
        body = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        body.alpha_composite(img, (round(128 - w / 2), CANVAS - TARGET_H))
        body.save(BASE / f"shime{frame}.png")  # revision base = Gekko only
        canvas = body.copy()
        cx, bottom, h, rot = WINGMAN[frame]
        sprite = hop.resize((round(hop.width * h / hop.height), h),
                            Image.LANCZOS)
        if rot:
            sprite = sprite.rotate(rot, resample=Image.BICUBIC, expand=True)
        canvas.alpha_composite(sprite, (cx - sprite.width // 2,
                                        bottom - sprite.height))
        canvas.save(FRAMES / f"shime{frame}.png")
        print(f"shime{frame}: raw={raw.size} body_w={w} "
              f"bbox={canvas.getchannel('A').getbbox()}")


if __name__ == "__main__":
    main()
