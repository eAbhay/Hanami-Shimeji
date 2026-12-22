#!/usr/bin/env python3
"""Revision of reyna-chibi frames 4 and 5-10 (owner request 2026-12-22).

Owner: "Reyna falling can be in her invincible state, reyna hanging can
be the aura sucking animation she does, something like flying while
sucking aura from the mouse pointer."

Source: pose-sheet-revision-fall-held.webp (2x2 grid on flat green,
generated with master-reference.png as locked reference):
  top-left     spectral/invincible (Dismiss) falling pose  -> shime4
  top-right    hovering, gentle aura stream to raised hand -> shime5
  bottom-left  hovering, intense two-handed aura vortex   -> shime6
  bottom-right dynamic flying aura pose                    -> swing base
Swing frames 8/10 are that flying pose rotated about the aura-stream
tip (the grip/cursor point): its body hangs right of the tip, hair
trailing right, face left. It must NOT be reused for 7/9 — rotating
it left still leaves the hair streaming right across the grip line.
7/9 instead use pose-sheet-swing-left.webp (single pose on flat
green, master reference locked, generated 2026-12-22 swing-direction
fix): body left of the aura tip, clawing up-right toward it, hair
trailing left/down, face in left profile. The base pose already
hangs far left, so 9 is it near-as-drawn (biggest left tilt) and 7
is rotated toward centre (smaller tilt). In every held frame the
magenta stream tip sits on the grip at (128, 8) and the PACK-FORMAT
swing rule holds by head/torso position, not aura centroid: 7/9
head and torso left of x=128, 8/10 right, 9/10 biggest tilt. No
hair spike: hair is normal, she flies and sucks soul aura from the
cursor.

IMPORTANT: this script is the reproducible path for frames 4-10.
Re-running process_frames.py would overwrite this revision with the
old fall / hair-hang frames; if that ever happens, re-run this script
afterwards. Only shime4.png and shime5..10.png are written here.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
GRIP = (128, 8)          # aura-stream tip / cursor point in held frames
SHEET = "pose-sheet-revision-fall-held.webp"
# Pose seeds (x, y) in the 2048x2048 sheet; components (incl. detached
# wisps/orbs) are assigned to the nearest seed.
SEEDS = {
    "fall": (500, 560),
    "held_a": (1500, 520),
    "held_b": (540, 1480),
    "swing": (1530, 1480),
}
FALL_HEIGHT = 212        # spectral body height on canvas (stand ~209)
HELD_HEIGHT = 226        # aura tip to feet; body ~150 like old held
SWING_HEIGHT = 208       # slightly smaller so far tilts don't clip
FALL_ALPHA = 0.90        # spectral translucency on top of painted ghost
# Tilt (deg) relative to the angle that centres the body under the
# grip; positive tilt = body hangs LEFT of grip. (PIL rotate() is
# counter-clockwise, which moves a hanging body right, so the applied
# angle is negated in place_held.)
HELD_TILT = {"held_a": -4.0, "held_b": 5.0}
# Right swing only: the revision-sheet flying pose hangs right.
SWING_TILT = {8: -13.0, 10: -25.0}
# Left swing: dedicated left-side pose (see docstring). Its aura is
# shorter, so a slightly smaller tip-to-feet height matches the
# 8/10 body size. PIL rotate() is counter-clockwise, which swings a
# left-hanging body toward centre, so 7 (smaller tilt) gets the
# larger angle and 9 (far left, biggest tilt) stays near as-drawn.
LEFT_SHEET = "pose-sheet-swing-left.webp"
LEFT_SWING_HEIGHT = 200
LEFT_SWING_ROT = {7: 14.0, 9: 2.0}


def keyed_rgba(name):
    """Same chroma key + despill as process_frames.py."""
    im = np.asarray(Image.open(SRC / name).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    return rgba, green_excess < 60


def extract_poses(rgba, mask):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))  # (y, x)
    groups = {k: [] for k in SEEDS}
    for i in range(n):
        if sizes[i] < 150:
            continue
        cy, cx = cents[i]
        key = min(SEEDS, key=lambda k: (cx - SEEDS[k][0]) ** 2
                  + (cy - SEEDS[k][1]) ** 2)
        groups[key].append(i + 1)
    poses = {}
    for key, lids in groups.items():
        own = np.isin(lab, lids)
        keep = ndimage.binary_dilation(own, iterations=2)
        ys, xs = np.where(own)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = rgba[y0:y1, x0:x1].copy()
        crop[~keep[y0:y1, x0:x1], 3] = 0
        img = Image.fromarray(crop, "RGBA")
        bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
        img = img.crop(bbox)
        img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
        poses[key] = img
        print(f"{key}: raw crop {img.size} from sheet x{x0}-{x1} y{y0}-{y1}")
    return poses


def extract_single_pose(name):
    """One pose on green: keep every component >=150px (incl. orbs)."""
    rgba, mask = keyed_rgba(name)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    own = np.isin(lab, [i + 1 for i in range(n) if sizes[i] >= 150])
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    img = img.crop(bbox)
    img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))
    print(f"left swing pose: raw crop {img.size} from {name}")
    return img


def despill(img):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def scaled(img, target_h):
    s = target_h / img.height
    return despill(img.resize((round(img.width * s), target_h),
                               Image.LANCZOS))


def tip_and_centre_angle(img, tip_rows=5):
    """Aura tip (topmost pixels) and CCW angle centring body under it."""
    a = np.asarray(img.getchannel("A"))
    ys, xs = np.where(a > 40)
    top = ys.min()
    tip_x = float(np.median(xs[ys <= top + tip_rows]))
    body = ys > top + 0.38 * img.height   # below the aura stream
    dx = float(xs[body].mean()) - tip_x
    dy = float(ys[body].mean()) - top
    return (tip_x, float(top)), math.degrees(math.atan2(dx, dy))


def place_at_grip(img, pil_angle, tip_rows=5):
    """Rotate about the aura tip by pil_angle (CCW); tip on GRIP."""
    (tip_x, tip_y), centre = tip_and_centre_angle(img, tip_rows)
    big = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    big.alpha_composite(img, (512 - round(tip_x), 512 - round(tip_y)))
    big = big.rotate(pil_angle, resample=Image.BICUBIC,
                     center=(512, 512))
    out = big.crop((512 - GRIP[0], 512 - GRIP[1],
                    512 - GRIP[0] + CANVAS, 512 - GRIP[1] + CANVAS))
    return despill(out), centre


def place_held(img, tilt):
    """Centre body under grip, then apply tilt (positive = left)."""
    _, centre = tip_and_centre_angle(img)
    return place_at_grip(img, -(centre + tilt))


def place_fall(img):
    img = scaled(img, FALL_HEIGHT)
    # Stronger despill: the painted spectral glow over green keys to a
    # mint halo; cap green well below red/blue so it reads magenta.
    arr = np.asarray(img).astype(np.float32)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              0.55 * np.maximum(arr[:, :, 0], arr[:, :, 2]))
    arr[:, :, 3] *= FALL_ALPHA
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((CANVAS - img.width) // 2,
                                 CANVAS - 6 - img.height))
    return canvas


def report(frame, img):
    a = np.asarray(img)
    ys, xs = np.where(a[:, :, 3] > 40)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    excess = a[:, :, 1].astype(np.int16) - np.maximum(
        a[:, :, 0], a[:, :, 2]).astype(np.int16)
    fringe = int(((a[:, :, 3] > 40) & (excess > 30)).sum())
    body = ys > 90
    body_cx = float(xs[body].mean()) if body.any() else float("nan")
    top_xs = xs[ys <= ys.min() + 5]
    # Side proof by body, not aura centroid: largest skin component
    # (face) range, plus median/percentiles of non-aura/non-skin
    # pixels in the torso band just below the face (arm/hair tails
    # widen the percentiles; the median is the torso). Swing rule:
    # face range and torso median left of 128 in 7/9, right in 8/10.
    ai = a.astype(int)
    opaque = ai[:, :, 3] > 40
    skin = (opaque & (ai[:, :, 0] > 180) & (ai[:, :, 1] > 110)
            & (ai[:, :, 1] < 215) & (ai[:, :, 2] < 190)
            & (ai[:, :, 0] > ai[:, :, 2] + 35))
    lab, n = ndimage.label(skin)
    head = "headskin=none"
    torso = ""
    if n:
        sizes = ndimage.sum(skin, lab, range(1, n + 1))
        hy, hx = np.where(lab == int(np.argmax(sizes)) + 1)
        head = (f"headskin_x={hx.min()}-{hx.max()} "
                f"headskin_y={hy.min()}-{hy.max()}")
        band = np.zeros_like(opaque)
        band[hy.max() + 2:hy.max() + 44, :] = True
        aura = ((ai[:, :, 0] > 165) & (ai[:, :, 2] > 110)
                & (ai[:, :, 1] < 135) & (ai[:, :, 0] > ai[:, :, 1] + 70))
        ty, tx = np.where(opaque & band & ~aura & ~skin)
        p10, p90 = np.percentile(tx, [10, 90])
        torso = (f" torso_band_x_p10-p90={p10:.0f}-{p90:.0f} "
                 f"torso_band_median_x={float(np.median(tx)):.0f}")
    print(f"shime{frame}.png bbox={bbox} w={bbox[2]-bbox[0]} "
          f"h={bbox[3]-bbox[1]} top_x={float(np.median(top_xs)):.0f} "
          f"body_cx(y>90)={body_cx:.0f} fringe={fringe} {head}{torso}")


def contact_sheet(frames, out_name):
    label_h, cols = 26, len(frames)
    sheet = Image.new("RGB", (cols * CANVAS, CANVAS + label_h),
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
        # grip line x=128 full height: swing side check at a glance
        d.line([x + GRIP[0], 0, x + GRIP[0], CANVAS],
               fill=(255, 0, 0), width=2)
        img = Image.open(OUT / f"shime{frame}.png")
        sheet.paste(img, (x, 0), img)
        d.rectangle([x, CANVAS, x + CANVAS - 1, CANVAS + label_h - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, CANVAS + 4), f"shime{frame}",
               fill=(255, 255, 255), font=font)
    sheet.save(SRC / out_name, optimize=True)
    print(f"contact sheet: {SRC / out_name} {sheet.size}")


def main():
    rgba, mask = keyed_rgba(SHEET)
    poses = extract_poses(rgba, mask)

    fall = place_fall(poses["fall"])
    fall.save(OUT / "shime4.png")
    report(4, fall)

    for frame, key in ((5, "held_a"), (6, "held_b")):
        img, centre = place_held(scaled(poses[key], HELD_HEIGHT),
                                 HELD_TILT[key])
        img.save(OUT / f"shime{frame}.png")
        print(f"  {key} centre_angle={centre:.1f} tilt={HELD_TILT[key]}")
        report(frame, img)

    swing = scaled(poses["swing"], SWING_HEIGHT)
    for frame, tilt in SWING_TILT.items():
        img, centre = place_held(swing, tilt)
        img.save(OUT / f"shime{frame}.png")
        print(f"  swing(right) centre_angle={centre:.1f} tilt={tilt}")
        report(frame, img)

    # tip_rows=1: this pose's flame tip is a thin diagonal, so the
    # default 5-row median sits right of the true tip and would
    # leave the grip point off the flame.
    left = scaled(extract_single_pose(LEFT_SHEET), LEFT_SWING_HEIGHT)
    for frame, rot in LEFT_SWING_ROT.items():
        img, centre = place_at_grip(left, rot, tip_rows=1)
        img.save(OUT / f"shime{frame}.png")
        print(f"  swing(left) centre_angle={centre:.1f} rot_ccw={rot}")
        report(frame, img)

    contact_sheet([1, 4, 5, 6, 7, 8, 9, 10],
                  "revision-contact-sheet.png")


if __name__ == "__main__":
    main()
