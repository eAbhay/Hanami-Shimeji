#!/usr/bin/env python3
"""Walk fix (2026-12-23): replace shime2/3 (front/3-4, same phase) with
strict left-profile opposite phases from pose-fix-shime2-3-walk.webp
(left pose = shime2: near arm back + far arm forward, near leg forward;
right pose = shime3: near arm forward + far arm back, near leg trailing).
The generated sheet drew both leg pairs in the same near-forward layering,
so shime3's forward (far) leg+sneaker are darkened x0.70 in processing to
read as the far leg behind the bright near trailing leg/pouch.
Green key + despill mirrors chamber process_walkfix.py. Placed at shime1
visible height, bbox centred x=128, feet baseline y=256.
Old frames backed up as frames/shime{2,3}-pre-walkfix.png.
Do NOT re-run process_frames.py afterwards (restores old walk frames).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
CANVAS = 256


def despill(img, cap=18):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + cap)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def keyed_pose(name, side):
    """side 0 = left figure, 1 = right figure of a two-pose green sheet."""
    im = np.asarray(Image.open(SRC / name).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    labels, n = ndimage.label(alpha > 0.16)
    sizes = ndimage.sum(alpha > 0.16, labels, range(1, n + 1))
    big = [i + 1 for i in np.argsort(sizes)[::-1][:2]]
    cents = ndimage.center_of_mass(alpha > 0.16, labels, big)
    chosen = big[sorted(range(2), key=lambda i: cents[i][1])[side]]
    rgba[labels != chosen, 3] = 0
    img = Image.fromarray(rgba, "RGBA")
    img = img.crop(img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox())
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return img


def darken_far_forward_leg(img):
    """shime3 only: forward leg (left, below jacket) is the far leg."""
    arr = np.asarray(img).astype(np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    mask = (yy > 0.63 * h) & (xx < 0.45 * w) & (arr[:, :, 3] > 40)
    arr[mask, :3] *= 0.70
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def fringe(img):
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 30)).sum())


def place(raw, target_h, out):
    w = round(raw.width * target_h / raw.height)
    img = despill(raw.resize((w, target_h), Image.LANCZOS))
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((CANVAS - w) // 2, CANVAS - target_h))
    canvas.save(FRAMES / out)
    bbox = canvas.getchannel("A").getbbox()
    print(f"{out} raw={raw.size} placed w={w} h={target_h} bbox={bbox} "
          f"centre_x={(bbox[0] + bbox[2]) / 2} fringe={fringe(canvas)}")


def main():
    ref = Image.open(FRAMES / "shime1.png").getchannel("A").getbbox()
    target_h = ref[3] - ref[1]
    place(keyed_pose("pose-fix-shime2-3-walk.webp", 0), target_h, "shime2.png")
    raw3 = darken_far_forward_leg(keyed_pose("pose-fix-shime2-3-walk.webp", 1))
    place(raw3, target_h, "shime3.png")


if __name__ == "__main__":
    main()
