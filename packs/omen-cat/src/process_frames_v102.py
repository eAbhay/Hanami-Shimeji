#!/usr/bin/env python3
"""v1.0.2 fix: restore default (100%) frame size; hanami-pet.json scale:0.4 now handles on-screen size. Swing direction/tilt/grip retained from v1.0.1.

- shime8/shime10 redrawn (pose-fix-shime8-10.webp): body hangs RIGHT of the
  cape knot, 10 swung further than 8, cat still facing left.
- shime7/shime9 re-extracted from the Stage 1 sheet (body hangs LEFT).
- Tilt order per Hanami swing [9,7,1,8,10]: far ends 9 (left) and 10
  (right) get the biggest tilts, 7 and 8 the smaller ones.
  PIL rotate() is counter-clockwise; negative = body swings left.
  7:-3.5, 9:-10, 8:+3.5, 10:+10 (on top of the redrawn rightward lean).
- Grip knot placed at (128,16) in every held frame (5-10) so the pet
  does not jump under the cursor.
- Frames restored to default full size in the 256 canvas (SIZE=1.0);
  anchors unchanged (floor 128,256; grip 128,16; ceiling 128,8;
  wall 24,256; windowsill seat 128,188/182; pull-up 192/170,256).
  Source frames are the pre-shrink src/frames-v1.0.0/ set; the 40%
  v1.0.1 frames are backed up in src/frames-v1.0.1/.
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
BACKUP = SRC / "frames-v1.0.0"
CANVAS = 256
GRIP = (128, 16)
TILT = {7: -3.5, 8: 3.5, 9: -10.0, 10: 10.0}
SIZE = 1.0

ANCHOR = {n: (128, 256) for n in range(1, 47)}
ANCHOR.update({n: GRIP for n in range(5, 11)})
ANCHOR.update({n: (24, 256) for n in range(12, 17)})
ANCHOR.update({n: (128, 8) for n in (23, 24, 25)})
ANCHOR.update({30: (128, 188), 31: (128, 188), 32: (128, 182), 33: (128, 188),
               36: (192, 256), 37: (170, 256)})


def keyed(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - excess) / 65.0, 0.0, 1.0)
    g_despill = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despill, b, alpha * 255.0]).astype(np.uint8)
    return rgba, excess < 60


def extract(rgba, mask, label_id, lab):
    own = lab == label_id
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return img


def components(mask, count):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    top = list(np.argsort(sizes)[::-1][:count] + 1)
    cents = ndimage.center_of_mass(mask, lab, top)
    if count == 10:  # Stage 1 sheet: two columns of five
        order = sorted(range(10), key=lambda i: (cents[i][0] > 512, cents[i][1]))
    else:            # left to right
        order = sorted(range(count), key=lambda i: cents[i][1])
    return lab, [top[i] for i in order]


def knot(img):
    a = np.asarray(img.getchannel("A"))
    ys, xs = np.where(a > 40)
    top = ys.min()
    return float(xs[ys == top].mean()), float(top)


def place_held(img, tilt):
    """Rotate around the knot, put the knot exactly at GRIP.
    At default (100%) size the streaming cape of shime6/7 would clip the
    right canvas edge with the grip centred, so the region right of the
    grip is squeezed horizontally just enough to fit (max extent 120px).
    shime10 was redrawn compact (pose-fix-shime10-v102.webp, cape drapes
    down) because its v1.0.1 cape streamed 222px right of the grip."""
    img = img.resize((round(img.width * SIZE), round(img.height * SIZE)),
                     Image.LANCZOS)
    kx, ky = knot(img)
    big = Image.new("RGBA", (CANVAS * 3, CANVAS * 3), (0, 0, 0, 0))
    big.alpha_composite(img, (CANVAS - round(kx), CANVAS - round(ky)))
    if tilt:
        big = big.rotate(tilt, resample=Image.BICUBIC, center=(CANVAS, CANVAS))
    bbox = big.getchannel("A").getbbox()
    right = bbox[2] - CANVAS
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    left = big.crop((CANVAS - GRIP[0], CANVAS - GRIP[1], CANVAS,
                     CANVAS - GRIP[1] + CANVAS))
    canvas.alpha_composite(left, (0, 0))
    factor = min(1.0, 120 / right) if right > 120 else 1.0
    right_w = round((CANVAS - GRIP[0]) / factor)
    right_img = big.crop((CANVAS, CANVAS - GRIP[1], CANVAS + right_w,
                          CANVAS - GRIP[1] + CANVAS))
    if factor < 1.0:
        right_img = right_img.resize((CANVAS - GRIP[0], CANVAS), Image.LANCZOS)
    canvas.alpha_composite(right_img, (GRIP[0], 0))
    return canvas


def shrink(img, anchor):
    """Scale content to SIZE toward the anchor point (anchor stays fixed)."""
    small = img.resize((round(CANVAS * SIZE), round(CANVAS * SIZE)), Image.LANCZOS)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(small, (round(anchor[0] * (1 - SIZE)),
                                   round(anchor[1] * (1 - SIZE))))
    return canvas


def main():
    if not BACKUP.exists():
        shutil.copytree(FRAMES, BACKUP)
    held = {}
    # 7 + 9 from Stage 1 sheet at the original uniform scale
    rgba, mask = keyed(SRC / "pose-sheet-shime1-10.webp")
    lab, ids = components(mask, 10)
    for frame in (7, 9):
        img = extract(rgba, mask, ids[frame - 1], lab)
        img = img.resize((round(img.width * 0.47), round(img.height * 0.47)),
                         Image.LANCZOS)
        held[frame] = place_held(img, TILT[frame])
    # 8 redrawn (v1.0.1 sheet), scaled to match held height ~212px
    rgba, mask = keyed(SRC / "pose-fix-shime8-10.webp")
    lab, ids = components(mask, 2)
    img = extract(rgba, mask, ids[0], lab)
    s = 224 / img.height  # match far-swing shime9 height
    img = img.resize((round(img.width * s), round(img.height * s)),
                     Image.LANCZOS)
    held[8] = place_held(img, TILT[8])
    # 10 redrawn compact for v1.0.2 (cape drapes down, fits at 100%)
    rgba, mask = keyed(SRC / "pose-fix-shime10-v102.webp")
    lab, ids = components(mask, 1)
    img = extract(rgba, mask, ids[0], lab)
    s = 224 / img.height  # match far-swing shime9 height
    img = img.resize((round(img.width * s), round(img.height * s)),
                     Image.LANCZOS)
    held[10] = place_held(img, TILT[10])
    # 5 + 6: keep art, knot to GRIP (squeeze if cape would clip)
    for frame in (5, 6):
        img = Image.open(BACKUP / f"shime{frame}.png")
        held[frame] = place_held(img, 0)
    for n in range(1, 47):
        img = held.get(n) or Image.open(BACKUP / f"shime{n}.png")
        out = img if n in held else shrink(img, ANCHOR[n])
        out.save(FRAMES / f"shime{n}.png")
        extra = ""
        if n in range(5, 11):
            extra = f" knot={tuple(round(v,1) for v in knot(out))}"
        print(f"shime{n} bbox={out.getchannel('A').getbbox()}{extra}")


if __name__ == "__main__":
    main()
