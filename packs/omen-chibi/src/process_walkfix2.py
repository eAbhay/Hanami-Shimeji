#!/usr/bin/env python3
"""Walk fix 2 (2026-12-23): replace shime2/3 (near-identical phase) with
strict left-profile CONTRALATERAL opposite phases (forward arm opposite
side to forward leg). shime2 = pose-fix-shime2-walkfix2.webp (near leg
forward bent, far leg trailing, near arm BACK, far arm forward);
shime3 = pose-fix-shime3-walkfix2.webp (far leg forward bent, near leg
trailing, near arm FORWARD, far arm back). Cape flares lifted diagonal-back in 2, hangs low dragging in 3.
Green key + despill mirrors anya-chibi process_walkfix.py. Placed at
shime1 visible height, bbox centred x=128, feet baseline y=256.
Old frames backed up as frames/shime{{2,3}}-pre-walkfix2.png.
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


def keyed_pose(name):
    im = np.asarray(Image.open(SRC / name).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    labels, n = ndimage.label(alpha > 0.16)
    sizes = ndimage.sum(alpha > 0.16, labels, range(1, n + 1))
    chosen = int(np.argmax(sizes)) + 1
    rgba[labels != chosen, 3] = 0
    img = Image.fromarray(rgba, "RGBA")
    img = img.crop(img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox())
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return img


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
    place(keyed_pose("pose-fix-shime2-walkfix2.webp"), target_h, "shime2.png")
    place(keyed_pose("pose-fix-shime3-walkfix2.webp"), target_h, "shime3.png")


if __name__ == "__main__":
    main()
