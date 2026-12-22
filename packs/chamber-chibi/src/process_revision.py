#!/usr/bin/env python3
"""Revision frames for chamber-chibi (owner change request 2026-12-22).

"Hanging from mouse is weird, instead use his long gun where he is aiming
at the mouse with that sniper. Idle he can be flexing his card etc."

Sources (flat green sheets):
  pose-sheet-revision-card-sniper.webp pose 2 -> shime1 stand, gold
    card presented between fingers, hand on hip (clearer card);
    pose 1 -> shime44 idle, gold card flexed beside face.
    (Its poses 3-4 aim too small-bodied; superseded by:)
  pose-sheet-revision-sniper.webp pose 1 -> shime5 resist: aiming
    long golden Tour De Force sniper up at the cursor, large chibi,
    muzzle just above head; also the base for right swing shime8/10.
    pose 2 -> shime6 resist variation: same aim, legs kicked apart.
  pose-sheet-revision-sniper-left.webp (single pose) -> left swing
    shime7/9 base: head/torso/legs hang LEFT of the muzzle, long
    golden sniper angled up-right to the grip, face three-quarter
    turned left/up. (Rotating shime5 alone cannot do this: its head
    stays right of the grip in 7/9, only the rifle/legs go left.)

Held/swing geometry: the rifle muzzle tip is pinned at the grip point
(128, 10) in every frame 5-10, so the barrel always points at the mouse.
Swing frames rotate their base pose about that tip (PIL +angle = body
swings right). Left base is already diagonal (body left, barrel
up-right), so +12deg brings shime7 toward centre (small tilt) and
+2deg leaves shime9 far left (biggest tilt, still a readable aim, not
sideways). Right base (shime5, body right of a near-vertical barrel)
rotates +6deg for shime8 and +16deg for shime10 (far right, biggest
tilt). Resulting body side per PACK-FORMAT: head AND torso left of
x=128 in 7/9, right of x=128 in 8/10, far ends 9/10 biggest tilt.

This script is the reproducible path for frames 1, 5-10, 44 ONLY.
Do NOT re-run process_frames.py after this revision: it would restore
the old collar-hang held frames and plain stand/head-tilt from the
original sheets. Run order for a full rebuild: process_frames.py,
then process_revision.py, then build_pack.py.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
GRIP = (128, 10)          # muzzle tip / cursor point in frames 5-10
IDLE_HEIGHT = 209         # matches original stand height
AIM_HEIGHT = 224          # tip y=10 .. feet ~244, leaves swing room
LEFT_AIM_HEIGHT = 225     # diagonal left pose; matches aim scale, fits grip
# PIL: + = body swings right. 7 small tilt / 9 far left from the left
# base; 8 small tilt / 10 far right from the shime5 right base.
LEFT_SWING_ROTATION = {7: 12.0, 9: 2.0}
RIGHT_SWING_ROTATION = {8: 6.0, 10: 16.0}


def keyed_rgba(name):
    im = np.asarray(Image.open(SRC / name).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    return rgba, green_excess < 60


def sheet_poses(mask, count=4):
    """Main bodies by x order; detached extras (sparkles) to nearest main."""
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    mains = [i for i in range(n) if sizes[i] >= 20000]
    mains.sort(key=lambda i: cents[i][1])
    assert len(mains) == count, (len(mains), count)
    groups = [[m + 1] for m in mains]
    for i in range(n):
        if i in mains or sizes[i] < 200:
            continue
        cy, cx = cents[i]
        j = min(range(count),
                key=lambda k: (cents[mains[k]][0] - cy) ** 2
                + (cents[mains[k]][1] - cx) ** 2)
        groups[j].append(i + 1)
    return [np.isin(lab, lids) for lids in groups]


def extract(rgba, own):
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    img = img.crop(bbox)
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    return img


def despill(img):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def scaled(raw, height):
    w = round(raw.width * height / raw.height)
    return despill(raw.resize((w, height), Image.LANCZOS))


def place_idle(raw):
    """Floor anchor: feet at y=256, bbox centred on x=128."""
    img = scaled(raw, IDLE_HEIGHT)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x = max(0, min(round(CANVAS / 2 - img.width / 2), CANVAS - img.width))
    canvas.alpha_composite(img, (x, CANVAS - img.height))
    return canvas


def place_aim(raw, height=AIM_HEIGHT):
    """Muzzle tip (mean x of top rows) pinned at GRIP (128, 10)."""
    img = scaled(raw, height)
    a = np.asarray(img.getchannel("A"))
    ys, xs = np.where(a > 40)
    top = ys.min()
    tip_x = float(xs[ys <= top + 5].mean())
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(img, (round(GRIP[0] - tip_x), GRIP[1] - top))
    return canvas


def swing(base, angle):
    """Rotate the placed aim frame about the grip/muzzle tip."""
    big = Image.new("RGBA", (CANVAS * 3, CANVAS * 3), (0, 0, 0, 0))
    big.alpha_composite(base, (CANVAS, CANVAS))
    big = big.rotate(angle, resample=Image.BICUBIC,
                     center=(CANVAS + GRIP[0], CANVAS + GRIP[1]))
    return despill(big.crop((CANVAS, CANVAS, CANVAS * 2, CANVAS * 2)))


def fringe(img):
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 30)).sum())


def report(frame, img):
    a = np.asarray(img.getchannel("A"))
    ys, xs = np.where(a > 40)
    bbox = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    # body side: centroid x of opaque pixels below the grip row band,
    # plus head/torso x-ranges excluding the gold rifle (a centroid
    # including the rifle does not prove which side the body is on)
    body = xs[ys > 60]
    arr = np.asarray(img).astype(int)
    gold = (arr[:, :, 0] - arr[:, :, 2] > 70) & (arr[:, :, 0] > 110)
    nongold = (arr[:, :, 3] > 40) & ~gold
    bands = []
    for y0, y1 in ((50, 140), (140, 200)):
        bys, bxs = np.where(nongold[y0:y1])
        bands.append(f"y{y0}-{y1}:x{bxs.min()}-{bxs.max()}")
    print(f"shime{frame}.png bbox={bbox} w={bbox[2]-bbox[0]} "
          f"h={bbox[3]-bbox[1]} centroid_x={xs.mean():.0f} "
          f"body_centroid_x={body.mean():.0f} fringe={fringe(img)} "
          f"nongold {' '.join(bands)}")


def contact_sheet(frames, out):
    label_h = 26
    sheet = Image.new("RGB", (len(frames) * CANVAS, CANVAS + label_h),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i, frame in enumerate(frames):
        x = i * CANVAS
        for cy in range(0, CANVAS, 16):
            for cx in range(0, CANVAS, 16):
                if (cx // 16 + cy // 16) % 2:
                    d.rectangle([x + cx, cy, x + cx + 15, cy + 15],
                                fill=(204, 204, 204))
        img = Image.open(OUT / f"shime{frame}.png")
        sheet.paste(img, (x, 0), img)
        # grip marker for held frames
        if frame in (5, 6, 7, 8, 9, 10):
            d.ellipse([x + GRIP[0] - 4, GRIP[1] - 4,
                       x + GRIP[0] + 4, GRIP[1] + 4], outline=(255, 0, 0),
                      width=2)
        d.rectangle([x, CANVAS, x + CANVAS - 1, CANVAS + label_h - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, CANVAS + 4), f"shime{frame}",
               fill=(255, 255, 255), font=font)
    sheet.save(out, optimize=True)
    print(f"revision contact sheet: {out} {sheet.size}")


def main():
    rgba, mask = keyed_rgba("pose-sheet-revision-card-sniper.webp")
    card = [extract(rgba, own) for own in sheet_poses(mask, 4)]
    rgba, mask = keyed_rgba("pose-sheet-revision-sniper.webp")
    aim = [extract(rgba, own) for own in sheet_poses(mask, 2)]
    rgba, mask = keyed_rgba("pose-sheet-revision-sniper-left.webp")
    left_aim = extract(rgba, sheet_poses(mask, 1)[0])
    for i, p in enumerate(card, 1):
        print(f"card pose{i} raw={p.size}")
    for i, p in enumerate(aim, 1):
        print(f"aim pose{i} raw={p.size}")
    print(f"left aim pose raw={left_aim.size}")
    frames = {1: place_idle(card[1]), 44: place_idle(card[0]),
              5: place_aim(aim[0]), 6: place_aim(aim[1])}
    left_base = place_aim(left_aim, LEFT_AIM_HEIGHT)
    for frame, angle in LEFT_SWING_ROTATION.items():
        frames[frame] = swing(left_base, angle)
    for frame, angle in RIGHT_SWING_ROTATION.items():
        frames[frame] = swing(frames[5], angle)
    for frame in (1, 5, 6, 7, 8, 9, 10, 44):
        frames[frame].save(OUT / f"shime{frame}.png")
        report(frame, frames[frame])
    contact_sheet([1, 5, 6, 7, 8, 9, 10, 44],
                  Path("/tmp/chamber-revision-contact.png"))


if __name__ == "__main__":
    main()
