#!/usr/bin/env python3
"""Slice pose-sheet-shime11-19.webp into 256x256 transparent frames 11-19.

Mirrors packs/omen-chibi/src/process_frames_11_19.py: chroma-key the flat
green background, despill, take the 9 largest connected components in
row-major order, one uniform scale, feather the keyed edge, despill again
after downscaling. The sheet is 2048x2048, 3 cols x 3 rows.

Uniform scale is derived from the standing recover pose (shime19,
597px tall in-sheet) so it lands at the pack's ~209px standing height:
SCALE = 209/597 ~= 0.350. In-sheet heights: sit 593, wall climb/hold
531-610 (shime15 tallest, ponytail up while looking down), wall slide
581, leap 493 tall / 510 wide, squash 550, recover 597. On canvas that
gives sit ~208px (head+ponytail dominate, head size matches standing),
wall frames ~186-214px, leap ~179px wide.

Alignment: sit/squash/recover floor-anchored bottom=256, centred x;
wall frames 12-16 left bbox x=8 (grip against the left wall), bottom=256;
leap 17 centred both axes (airborne).

Sheet quirk: the generator drew a thin vertical wall line touching the
fingertips/soles in wall frames 12-16. It is part of the main component,
so for those frames any near-full-height column within 12px of the bbox
left edge (the line, occupancy >65% of bbox height) and everything left
of it is cleared before scaling -- at most ~6 sheet px (<3 canvas px),
leaving a clean flat wall contact. The pale speed streaks behind the
leap (17) key out as background / fall outside the component dilation.
Working material only; outfit reference is never published.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
STANDING_TARGET = 209  # shime19 height on canvas, matches standing frames
NAMES = {11: "sit", 12: "climb A", 13: "climb B", 14: "climb C",
         15: "wall hold down", 16: "wall slide", 17: "push-off",
         18: "bounce squash", 19: "recover"}


def keyed_rgba(name: str = "pose-sheet-shime11-19.webp"
               ) -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / name)
                    .convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~215, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    # Despill: cap green at the stronger of red/blue (+small allowance).
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def components(mask: np.ndarray):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    top = list(np.argsort(sizes)[::-1][:9] + 1)  # label ids of the 9 chibis
    cents = ndimage.center_of_mass(mask, lab, top)
    # Row-major: chunk the 9 centroids into 3 rows by y, sort each by x.
    by_y = sorted(range(9), key=lambda i: cents[i][0])
    order = []
    for row in range(3):
        order += sorted(by_y[row * 3:(row + 1) * 3],
                        key=lambda i: cents[i][1])
    return lab, [top[i] for i in order]


def extract(rgba: np.ndarray, lab: np.ndarray, label_id: int,
            frame: int) -> Image.Image:
    own = lab == label_id
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    if 12 <= frame <= 16:
        # Clear the drawn wall line (see module docstring): columns near
        # the left edge occupied for most of the bbox height, plus
        # everything left of the rightmost such column.
        occupancy = own[y0:y1, x0:x0 + 12].sum(axis=0)
        line_cols = np.where(occupancy > 0.65 * (y1 - y0))[0]
        if len(line_cols):
            crop[:, :line_cols.max() + 1, 3] = 0
            print(f"shime{frame}: cleared wall-line columns "
                  f"0..{line_cols.max()} of crop")
    img = Image.fromarray(crop, "RGBA")
    # Re-crop to surviving content (wall-line clearing shifts the bbox).
    bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    img = img.crop(bbox)
    # Feather the keyed edge by 1px to remove green fringe.
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    return img


def place(img: Image.Image, frame: int, scale: float) -> Image.Image:
    w, h = round(img.width * scale), round(img.height * scale)
    img = img.resize((w, h), Image.LANCZOS)
    # Downscale resampling mixes capped background green back into edge
    # pixels; despill again so no green fringe survives.
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if frame in (11, 18, 19):     # floor anchor: bottom=256, centred x
        x, y = (CANVAS - w) // 2, CANVAS - h
    elif 12 <= frame <= 16:       # wall grip left: left bbox x=8, bottom=256
        x, y = 8, CANVAS - h
    else:                         # 17 push-off leap: airborne, centred
        x, y = (CANVAS - w) // 2, (CANVAS - h) // 2
    canvas.alpha_composite(img, (x, y))
    return canvas


def fringe(img: Image.Image) -> int:
    a = np.asarray(img).astype(np.int16)
    return int(((a[:, :, 3] > 40)
                & (a[:, :, 1] > np.maximum(a[:, :, 0], a[:, :, 2]) + 30)).sum())


def contact_sheet() -> None:
    label_h = 26
    cols, rows = 3, 3
    sheet = Image.new("RGB", (cols * CANVAS, rows * (CANVAS + label_h)),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i in range(9):
        frame = 11 + i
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
        d.text((x + 8, y + CANVAS + 4), f"shime{frame} {NAMES[frame]}",
               fill=(255, 255, 255), font=font)
    out = SRC.parent / "preview-contact-shime11-19.png"
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    lab, label_ids = components(mask)
    extracted = {frame: extract(rgba, lab, label_id, frame)
                 for frame, label_id in zip(range(11, 20), label_ids)}
    scale = STANDING_TARGET / extracted[19].height
    print(f"uniform scale={scale:.4f} "
          f"(shime19 in-sheet h={extracted[19].height} -> {STANDING_TARGET}px)")
    for frame in range(11, 20):
        out = place(extracted[frame], frame, scale)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame}.png bbox={bbox} "
              f"w={bbox[2] - bbox[0]} h={bbox[3] - bbox[1]} "
              f"fringe={fringe(out)}")
    contact_sheet()


if __name__ == "__main__":
    main()
