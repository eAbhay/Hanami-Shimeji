#!/usr/bin/env python3
"""Slice pose-sheet-shime29-37.webp into 256x256 transparent frames 29-37.

Mirror of packs/omen-chibi/src/process_frames_29_37.py: same chroma-key /
despill, one uniform scale for all nine poses. SCALE=0.44 (tallest pose,
34 kunai-fan trot, 563px in-sheet -> 248px on canvas; front sit 29
417px -> 183px, matching the omen-chibi sit size; windowsill sits
517-552px -> 227-243px; pull-up hang 538px -> 237px). The blue-teal
jacket and cyan soles have b >= g, so the green despill caps do not
shift their colour.

Alignment:
- 29/34/35: bottom=256 (floor), horizontally centred.
- 30-33 windowsill sits: bbox top (ponytail) aligned identical at y=6,
  centred in x, so the seat line does not jump between phases. The
  measured seat proxy (first row below rel y=300 with >60 dark
  belt/pants pixels in the raw crop) lands at canvas y 162-169 across
  the four phases; printed per frame below. No ledge is drawn in-sheet.
- 36 pull-up: grip (bbox top) y=6, bbox right=248 (upper-right anchor).
- 37 climb-reach: grip (bbox top) y=6, bbox right=252.
Detached bits (falling kunai in 35) are assigned to the nearest pose.
Working material only; not published pack content.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.44
CANVAS = 256
FRAMES = list(range(29, 38))


def keyed_rgba():
    im = np.asarray(
        Image.open(SRC / "pose-sheet-shime29-37.webp").convert("RGB")
    ).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def components(mask):
    """Return {frame: [label_ids]} for the 9 poses, row-major."""
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    main = [int(i + 1) for i in order[:9]]
    cents = {lid: ndimage.center_of_mass(mask, lab, lid) for lid in main}
    # Row-major: sort by row band of centroid, then x.
    main.sort(key=lambda lid: (int(cents[lid][0] // 576), cents[lid][1]))
    groups = {frame: [lid] for frame, lid in zip(FRAMES, main)}
    # Assign detached extras (e.g. falling kunai) to nearest main pose.
    for i in order[9:]:
        lid = int(i + 1)
        if sizes[i] < 100:
            continue
        cy, cx = ndimage.center_of_mass(mask, lab, lid)
        frame = min(
            FRAMES,
            key=lambda f: (cents[groups[f][0]][0] - cy) ** 2
            + (cents[groups[f][0]][1] - cx) ** 2,
        )
        groups[frame].append(lid)
    return lab, groups


def extract(rgba, lab, label_ids):
    own = np.isin(lab, label_ids)
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    return img


def seat_proxy_y(raw):
    """Canvas y of the seat/belt line for windowsill sits 30-33.

    First raw row below rel y=300 carrying >60 dark belt/pants pixels,
    scaled and offset by the shared bbox-top placement (y=6).
    """
    arr = np.asarray(raw).astype(np.int16)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    dark = (a > 128) & (r < 70) & (g < 90) & (b < 130)
    cnt = dark.sum(axis=1)
    rows = [y for y in range(300, raw.height) if cnt[y] > 60]
    return 6 + round(rows[0] * SCALE) if rows else None


def place(img, frame):
    w, h = round(img.width * SCALE), round(img.height * SCALE)
    img = img.resize((w, h), Image.LANCZOS)
    # Despill again after resize: interpolation of green-blended edge
    # pixels can push green excess back up. Cap is safe for the blue-teal
    # jacket and cyan soles (b >= g) and white hair/sash (r ~ g ~ b).
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 10)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if frame in (29, 34, 35):          # floor anchor, centred
        x, y = (CANVAS - w) // 2, CANVAS - h
    elif frame in (30, 31, 32, 33):    # windowsill: bbox tops identical
        x, y = (CANVAS - w) // 2, 6
    elif frame == 36:                  # pull-up grip top, right side
        x, y = 248 - w, 6
    else:                              # 37 climb-reach grip top, right
        x, y = 252 - w, 6
    canvas.alpha_composite(img, (x, y))
    return canvas


def fringe(img):
    arr = np.asarray(img).astype(np.int16)
    excess = arr[:, :, 1] - np.maximum(arr[:, :, 0], arr[:, :, 2])
    return int(((arr[:, :, 3] > 40) & (excess > 25)).sum())


def contact_sheet():
    label_h, cols, rows = 26, 3, 3
    sheet = Image.new("RGB", (cols * CANVAS, rows * (CANVAS + label_h)),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    names = {29: "sit wave", 30: "edge look down", 31: "edge leg swing",
             32: "edge arm lift", 33: "edge settle", 34: "kunai fan trot",
             35: "kunai slipping", 36: "pull-up hang", 37: "climb reach"}
    for i, frame in enumerate(FRAMES):
        x, y = (i % cols) * CANVAS, (i // cols) * (CANVAS + label_h)
        for cy in range(0, CANVAS, 16):
            for cx in range(0, CANVAS, 16):
                if (cx // 16 + cy // 16) % 2:
                    d.rectangle([x + cx, y + cy, x + cx + 15, y + cy + 15],
                                fill=(204, 204, 204))
        img = Image.open(OUT / f"shime{frame}.png")
        sheet.paste(img, (x, y), img)
        d.rectangle([x, y + CANVAS, x + CANVAS - 1, y + CANVAS + label_h - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, y + CANVAS + 4), f"shime{frame} {names[frame]}",
               fill=(255, 255, 255), font=font)
    out = SRC.parent / "preview-contact-shime29-37.png"
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main():
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    lab, groups = components(mask)
    print(f"scale={SCALE}")
    for frame in FRAMES:
        raw = extract(rgba, lab, groups[frame])
        out = place(raw, frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        seat = seat_proxy_y(raw) if frame in (30, 31, 32, 33) else "-"
        print(f"shime{frame}.png raw={raw.size} bbox={bbox} "
              f"h={bbox[3] - bbox[1]} seat_y={seat} fringe={fringe(out)}")
    contact_sheet()


if __name__ == "__main__":
    main()
