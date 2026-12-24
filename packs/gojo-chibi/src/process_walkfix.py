#!/usr/bin/env python3
"""Walk-phase fix 2 (2026-12-23): regenerate BOTH shime2/3 as a matched
opposite-phase pair from src/pose-fix-walkfix2.webp (green-screen sheet,
exactly two sprites). Left sprite -> shime2: near leg forward bent, far
leg trailing back, near arm swung BACK, far arm forward. Right sprite
-> shime3: exact opposite (near leg back, far leg forward, near arm
FORWARD, far arm back). Far limbs are shaded darker/greyer (Gojo:
lighter blue-grey) so near/far reads at thumbnail size. Strict left
profile head/body in both, consistent with shime1.

Green key + despill mirrors the pack pipeline; deep-interior pixels
(eroded mask) are forced opaque and keep their original green channel
when excess < 90 so teal-green eyes survive the key. Placed at shime1
visible height, bbox centre x=128, feet baseline y=256.
Old frames backed up as frames/shime{2,3}-pre-walkfix2.png.
Do NOT re-run process_frames.py afterwards (restores old walk frames).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
CANVAS = 256
SHEET = "pose-fix-walkfix2.webp"


def despill(img, cap=18):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + cap)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def keyed_pose(side):
    """side 0 = left figure (shime2), 1 = right figure (shime3)."""
    im = np.asarray(Image.open(SRC / SHEET).convert("RGB")).astype(np.float32)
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
    mask = labels == chosen
    rgba[~mask, 3] = 0
    # Deep interior: force opaque; restore original green where it is
    # plausibly character colour (teal eyes), not background spill.
    interior = ndimage.binary_erosion(mask, iterations=5)
    rgba[interior, 3] = 255
    eye = interior & (excess < 90)
    rgba[eye, 1] = g[eye].astype(np.uint8)
    img = Image.fromarray(rgba, "RGBA")
    img = img.crop(img.getchannel("A").point(
        lambda a: 255 if a > 40 else 0).getbbox())
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return img


def fringe(img):
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 30)).sum())


def place(raw, target_h, out):
    w = round(raw.width * target_h / raw.height)
    img = despill(raw.resize((w, target_h), Image.LANCZOS))
    # Re-apply eye colour after despill would cap it: despill cap 18
    # keeps teal readable; alpha is already solid in the interior.
    bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    x = round(CANVAS / 2 - (bbox[0] + bbox[2]) / 2)
    y = CANVAS - bbox[3]
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(img, (x, y))
    canvas.save(FRAMES / out)
    cb = canvas.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    print(f"{out} raw={raw.size} placed w={w} h={target_h} bbox={cb} "
          f"centre_x={(cb[0] + cb[2]) / 2} bottom={cb[3]} "
          f"fringe={fringe(canvas)}")


def main():
    ref = Image.open(FRAMES / "shime1.png").getchannel("A").point(
        lambda a: 255 if a > 40 else 0).getbbox()
    target_h = ref[3] - ref[1]
    print(f"shime1 bbox={ref} target_h={target_h}")
    place(keyed_pose(0), target_h, "shime2.png")
    place(keyed_pose(1), target_h, "shime3.png")


if __name__ == "__main__":
    main()
