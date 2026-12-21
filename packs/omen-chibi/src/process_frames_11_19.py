#!/usr/bin/env python3
"""Slice pose-sheet-shime11-19.webp into 256x256 transparent frames 11-19.

Same chroma-key/despill/component approach as process_frames.py (Stage 1,
shime1-10). The sheet is 2048x2048, 3 cols x 3 rows. One uniform scale:
in-sheet heights are sit 468px, wall climb/hold 588-621px, wall slide
680px (cape billowing up), leap 472px tall / 663px wide, squash 403px,
recover 503px. SCALE=0.375 gives sit ~176px, wall frames ~221-233px,
slide ~255px (cape tip at canvas top), leap ~249px wide, and a hood
height matching Stage 1's ~209px standing frames. Alignment: sit/bounce
frames bottom=256 centred; wall frames left bbox x=8, bottom=256 (grip
against the left wall, custom anchor x=24 declared later); leap centred
with bbox bottom ~215. The sheet's shime12 read as one-armed with legs
dangling, so frame 12 comes from pose-shime12-regen.webp (single-pose
regen, character 663x1203 in-sheet) scaled by 228/1203 to the same
228px wall-frame height / head size as its neighbours. Working material
only (see ../CHARACTER.md).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.375
REGEN12_SCALE = 228 / 1203  # regen character height -> 228px on canvas
CANVAS = 256
NAMES = {11: "sit", 12: "climb A", 13: "climb B", 14: "climb C",
         15: "wall hold", 16: "wall slide", 17: "push-off",
         18: "bounce squash", 19: "bounce recover"}


def keyed_rgba(name: str = "pose-sheet-shime11-19.webp"
               ) -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / name)
                    .convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~140, character <60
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


def place(img: Image.Image, frame: int, scale: float = SCALE) -> Image.Image:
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
    else:                         # 17 push-off leap: centred, bbox bottom ~215
        x, y = (CANVAS - w) // 2, 215 - h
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
    # Frame 12 superseded by the single-pose regen (see module docstring).
    rgba12, mask12 = keyed_rgba("pose-shime12-regen.webp")
    lab12, n12 = ndimage.label(mask12)
    sizes12 = ndimage.sum(mask12, lab12, range(1, n12 + 1))
    regen12 = extract(rgba12, lab12, int(np.argmax(sizes12)) + 1)
    for frame, label_id in zip(range(11, 20), label_ids):
        if frame == 12:
            out = place(regen12, frame, REGEN12_SCALE)
        else:
            out = place(extract(rgba, lab, label_id), frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame}.png bbox={bbox} "
              f"w={bbox[2] - bbox[0]} h={bbox[3] - bbox[1]} "
              f"fringe={fringe(out)}")
    contact_sheet()


if __name__ == "__main__":
    main()
