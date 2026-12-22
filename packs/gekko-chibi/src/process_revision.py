#!/usr/bin/env python3
"""Revision (owner request 2026-12-22): Wingman in EVERY frame, integrated
per animation group, plus Dizzy/Mosh cameos.

Owner verbatim: "There are 3 gekko pets, try integrating them in different
animations. For example wingman can always be beside him, always, hanging
wingman also hangs from his leg, climbing wingaman stays on his back.
Things like that. For the other 2 they don't need to be in every frame
maybe one in an idle animation one while sleeping instead of wingman
there. Etc."

Method: composite, do NOT regenerate Gekko (identity stays locked).
- Wingman poses (hop / cling-arms-up / back-ride / sit-wave) generated on
  flat magenta in pet-sprite-sheet-wingman.webp, keyed with the same
  magenta-excess formula as process_frames.py.
- Dizzy (blue, sleepy) + Mosh (green) in pet-sprite-sheet-dizzy-mosh.webp.
- Frames 22/34/35/43 already have Wingman baked in (jump / overhead trot /
  slipping / dash) and 45 has him curled asleep baked in: left untouched.
  Dizzy takes the extra sleep slot in 45 (curled beside Gekko head) and
  Wingman keeps 21, resolving "instead of wingman there" without erasing
  the baked-in curled Wingman. Mosh cameos in idle 1 and 44.
- Idempotent: always composites from src/frames-base/ (pristine pre-revision
  frames, copied on first run), never onto already-composited frames.
  Do NOT re-run process_frames.py afterwards; it would wipe this revision
  (and frames-base would then be stale).

Placement table: frame -> list of (sprite, centre_x, bottom_y, height,
flip, rotation_deg, layer) where layer 'front' pastes over Gekko and
'back' pastes under him. Cling sprites sit beside the leg with arms
overlapping it (gripping the front of the leg) rather than hidden behind
it; back-ride sprites overlap the back edge of the torso.
"""
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
BASE = SRC / "frames-base"
SPRITES = SRC / "pet-sprites"


def keyed_rgba(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    excess = np.minimum(r, b) - g
    alpha = np.clip((115.0 - excess) / 65.0, 0.0, 1.0)
    sub = np.maximum(0.0, excess - 25.0) * 0.9
    rgba = np.dstack([r - sub, g, b - sub, alpha * 255.0]).clip(0, 255)
    return rgba.astype(np.uint8), excess < 75


def extract_sprites(sheet, names):
    """Largest len(names) components, assigned by quadrant/row order."""
    rgba, mask = keyed_rgba(SRC / sheet)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    big = sorted(range(n), key=lambda i: -sizes[i])[:len(names)]
    # row-major: top row first (y within 300px = same row), then x
    big.sort(key=lambda i: (round(cents[i][0] / 300), cents[i][1]))
    out = {}
    for name, i in zip(names, big):
        own = lab == i + 1
        keep = ndimage.binary_dilation(own, iterations=2)
        ys, xs = np.where(own)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = rgba[y0:y1, x0:x1].copy()
        crop[~keep[y0:y1, x0:x1], 3] = 0
        img = Image.fromarray(crop, "RGBA")
        out[name] = img
        SPRITES.mkdir(exist_ok=True)
        img.save(SPRITES / f"{name}.png")
        print(f"sprite {name}: {img.size}")
    return out


# (sprite, centre_x, bottom_y, height, flip, rotation, layer)
PLACEMENTS = {
    # floor: beside him near feet, hop bob varies across walk phases
    1:  [("sit", 60, 256, 52, False, 0, "front"),
         ("mosh", 178, 256, 48, False, 0, "front")],          # idle + Mosh
    2:  [("hop", 54, 254, 50, False, 0, "front")],
    3:  [("hop", 46, 243, 50, False, -6, "front")],           # airborne hop
    4:  [("cling", 216, 188, 56, False, 14, "front")],        # falling beside
    # held/swing 5-10: clinging to his leg, arms up gripping
    5:  [("cling", 122, 234, 58, False, 0, "front")],
    6:  [("cling", 152, 242, 56, False, 0, "front")],
    7:  [("cling", 108, 252, 54, False, -10, "front")],
    8:  [("cling", 168, 247, 54, False, 10, "front")],
    9:  [("cling", 88, 245, 54, False, -16, "front")],
    10: [("cling", 184, 237, 54, False, 16, "front")],
    11: [("sit", 32, 256, 50, False, 0, "front")],
    # wall climb 12-16: riding on his back (back = right side, facing left)
    12: [("ride", 124, 182, 56, True, -6, "front")],
    13: [("ride", 128, 178, 56, True, 4, "front")],
    14: [("ride", 122, 186, 56, True, -10, "front")],
    15: [("ride", 140, 212, 54, True, 0, "front")],
    16: [("ride", 106, 196, 54, True, 8, "front")],
    17: [("hop", 52, 142, 48, True, 0, "front")],  # leap faces right; follow
    18: [("sit", 229, 256, 46, False, 0, "front")],
    19: [("sit", 228, 256, 48, True, 0, "front")],
    20: [("ride", 126, 174, 52, True, 0, "front")],           # on back, creep
    21: [("sit", 188, 202, 50, False, 0, "front")],  # closed-eye sit on hip
    # 22 jump: Wingman already baked in
    # ceiling 23-25: clinging to leg
    23: [("cling", 152, 256, 58, False, 0, "front")],
    24: [("cling", 78, 238, 56, False, -14, "front")],
    25: [("cling", 158, 218, 56, False, 10, "front")],
    26: [("sit", 222, 256, 50, True, 0, "front")],
    27: [("sit", 36, 256, 50, False, 0, "front")],            # cheering grumpy
    28: [("sit", 228, 256, 48, False, 0, "front")],
    29: [("sit", 36, 256, 50, True, 0, "front")],             # waving back
    # windowsill 30-33: sitting beside him on the sill (seat line y=168)
    30: [("sit", 72, 186, 50, False, 0, "front")],
    31: [("sit", 206, 182, 50, True, 0, "front")],
    32: [("sit", 52, 186, 48, False, 0, "front")],
    33: [("sit", 74, 188, 52, True, 0, "front")],
    # 34 trot overhead / 35 slipping: Wingman already baked in
    36: [("cling", 166, 254, 56, False, 0, "front")],         # hanging off leg
    37: [("cling", 148, 238, 54, False, -8, "front")],
    38: [("sit", 196, 228, 48, False, 0, "front")],           # on hip, splat
    39: [("sit", 228, 256, 48, True, 0, "front")],
    40: [("sit", 216, 256, 52, True, 0, "front")],
    41: [("hop", 214, 246, 50, True, 0, "front")],
    42: [("hop", 220, 248, 50, False, 0, "front")],           # trailing run
    # 43 dash: Wingman already baked in
    44: [("sit", 54, 256, 52, False, 0, "front"),
         ("mosh", 182, 256, 46, True, 0, "front")],           # idle + Mosh
    45: [("dizzy", 38, 240, 54, False, 0, "front")],  # sleep: Dizzy behind head
    46: [("hop", 222, 252, 50, True, 0, "front")],
}


def prepare(sprite, height, flip, rotation):
    w = round(sprite.width * height / sprite.height)
    img = sprite.resize((w, height), Image.LANCZOS)
    if flip:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    if rotation:
        img = img.rotate(rotation, resample=Image.BICUBIC, expand=True)
    return img


def main():
    if not BASE.exists():
        shutil.copytree(FRAMES, BASE)
        print(f"pristine base copied to {BASE}")
    sprites = {}
    sprites.update(extract_sprites(
        "pet-sprite-sheet-wingman.webp", ["hop", "cling", "ride", "sit"]))
    sprites.update(extract_sprites(
        "pet-sprite-sheet-dizzy-mosh.webp", ["dizzy", "mosh"]))

    for n in range(1, 47):
        base = Image.open(BASE / f"shime{n}.png").convert("RGBA")
        places = PLACEMENTS.get(n, [])
        canvas = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        for name, cx, bottom, h, flip, rot, layer in places:
            if layer != "back":
                continue
            img = prepare(sprites[name], h, flip, rot)
            canvas.alpha_composite(img, (cx - img.width // 2, bottom - img.height))
        canvas.alpha_composite(base, (0, 0))
        for name, cx, bottom, h, flip, rot, layer in places:
            if layer != "front":
                continue
            img = prepare(sprites[name], h, flip, rot)
            canvas.alpha_composite(img, (cx - img.width // 2, bottom - img.height))
        canvas.save(FRAMES / f"shime{n}.png", optimize=True)
    print("composited 46 frames from frames-base")


if __name__ == "__main__":
    main()
