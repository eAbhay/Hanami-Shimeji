#!/usr/bin/env python3
"""Slice pose-sheet-shime1-10.webp into 256x256 transparent frames.

Chroma-keys the flat green background, isolates the 10 chibis as connected
components, scales every frame by one uniform factor, and aligns anchors
per pose group (floor frames 1-4 bottom-aligned at y=256, held/swing
frames 5-10 top-aligned with the hair-tie grip area at y~4). Swing frames
7-10 get a small pendulum rotation around the topmost (grip) point so the
four phases read as one swing arc. Working material only; not published
pack content. Mirrors the omen-chibi pipeline
(packs/omen-chibi/src/process_frames.py).

Sheet provenance: generated 5x2 pose sheet (master-reference.png +
jett-outfit-reference.jpg as identity/outfit references); cell 6 (resist B)
was regenerated singly and composited in because the sheet version had a
disembodied arm gripping the hair tie.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.485  # standing height ~431px in-sheet -> ~209px on canvas
CANVAS = 256
# PIL rotate() is counter-clockwise; a hanging body rotated CCW swings right.
SWING_ROTATION = {7: -8.0, 8: -3.0, 9: 3.0, 10: 8.0}


def keyed_rgba() -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / "pose-sheet-shime1-10.webp").convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~227, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    # Despill: cap green at the stronger of red/blue (+small allowance).
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def components(mask: np.ndarray):
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    top = list(np.argsort(sizes)[::-1][:10] + 1)  # label ids of the 10 chibis
    cents = ndimage.center_of_mass(mask, lab, top)
    # Sheet is 2288x1088, 5 cols x 2 rows; row split at y=544.
    order = sorted(range(10), key=lambda i: (cents[i][0] > 544, cents[i][1]))
    return lab, [top[i] for i in order]


def extract(rgba: np.ndarray, lab: np.ndarray, label_id: int) -> Image.Image:
    own = lab == label_id
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    # Feather the keyed edge by 1px to remove green fringe.
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    return img


def place(img: Image.Image, frame: int) -> Image.Image:
    w, h = round(img.width * SCALE), round(img.height * SCALE)
    img = img.resize((w, h), Image.LANCZOS)
    if frame in SWING_ROTATION:
        # Grip point: topmost opaque pixel (ponytail tip above the hair tie).
        a = np.asarray(img.getchannel("A"))
        ys, xs = np.where(a > 40)
        grip = (float(xs[ys.argmin()]), float(ys.min()))
        big = Image.new("RGBA", (CANVAS * 2, CANVAS * 2), (0, 0, 0, 0))
        big.alpha_composite(img, (CANVAS - round(grip[0]), CANVAS - round(grip[1])))
        big = big.rotate(SWING_ROTATION[frame], resample=Image.BICUBIC,
                         center=(CANVAS, CANVAS))
        img = big.crop(big.getchannel("A").getbbox())
        # Normalise swing phases to one hanging height (~224px, matching
        # the uniform scale; generated phases vary in aspect), keeping
        # sash/boots inside the canvas. Not filled to 248px: that would
        # upscale the character ~12% vs the standing frame.
        f = min(252 / img.width, 224 / img.height)
        if abs(f - 1.0) > 0.01:
            img = img.resize((round(img.width * f), round(img.height * f)),
                             Image.LANCZOS)
        # Rotation resampling can reintroduce green overshoot; despill again.
        arr = np.asarray(img).astype(np.int16)
        arr[:, :, 1] = np.minimum(arr[:, :, 1],
                                  np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
        img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    # Lanczos/rotation resampling can reintroduce green overshoot; despill
    # every frame last so measured green fringe is 0.
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x = (CANVAS - img.width) // 2
    if frame in (1, 2, 3, 4):     # floor anchor 128,256
        y = CANVAS - img.height
    else:                         # held/swinging: grip near top, consistent
        y = 4
    canvas.alpha_composite(img, (x, y))
    return canvas


def contact_sheet() -> None:
    label_h = 26
    cols, rows = 5, 2
    sheet = Image.new("RGB", (cols * CANVAS, rows * (CANVAS + label_h)),
                      (255, 255, 255))
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    names = {1: "stand", 2: "walk A", 3: "walk B", 4: "fall",
             5: "resist A", 6: "resist B", 7: "swing L", 8: "swing cL",
             9: "swing cR", 10: "swing R"}
    for i in range(cols * rows):
        x, y = (i % cols) * CANVAS, (i // cols) * (CANVAS + label_h)
        for cy in range(0, CANVAS, 16):
            for cx in range(0, CANVAS, 16):
                if (cx // 16 + cy // 16) % 2:
                    d.rectangle([x + cx, y + cy, x + cx + 15, y + cy + 15],
                                fill=(204, 204, 204))
        frame = Image.open(OUT / f"shime{i + 1}.png")
        sheet.paste(frame, (x, y), frame)
        d.rectangle([x, y + CANVAS, x + CANVAS - 1, y + CANVAS + label_h - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, y + CANVAS + 4), f"shime{i + 1} {names[i + 1]}",
               fill=(255, 255, 255), font=font)
    out = SRC.parent / "preview-contact-sheet.png"
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    lab, label_ids = components(mask)
    for frame, label_id in enumerate(label_ids, start=1):
        out = place(extract(rgba, lab, label_id), frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        arr = np.asarray(out).astype(np.int16)
        fringe = int(((arr[:, :, 3] > 40)
                      & (arr[:, :, 1] > np.maximum(arr[:, :, 0], arr[:, :, 2]) + 30)).sum())
        print(f"shime{frame}.png bbox={bbox} size={out.size} green_fringe_px={fringe}")
    contact_sheet()


if __name__ == "__main__":
    main()
