#!/usr/bin/env python3
"""Slice pose-sheet-shime20-28.webp into 256x256 transparent frames 20-28.

Mirrors packs/omen-chibi/src/process_frames_20_28.py: chroma-key the flat
green background, despill, isolate the 9 chibis, scale every frame by ONE
uniform factor, align per pose group. Working material only.

Differences for Jett: components are assigned by grid cell (not global
top-9) so the detached pale-cyan wind wisps in shime22 stay with the jump;
ceiling frames align the hand-grip centre (mean x of the topmost pixels)
to x=128 instead of the bbox centre, since swinging legs/sash would pull
the grip off-centre. No mirroring needed: the sheet's shime24/25 already
swing opposite ways.

Scale: 0.36 for all nine frames (sheet standing height ~580px -> ~209px).
Ceiling hang shime23 (610px in sheet) lands ~220px tall, top y=6.
Widest frame is the sprawl shime21 (684px) -> ~246px wide, fits canvas.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.36
CANVAS = 256
FRAMES = list(range(20, 29))
FLOOR = {20, 21, 26, 27, 28}   # bottom=256, centred
CEILING = {23, 24, 25}          # grip top y=6, grip centre x=128
# 22 jump: centred x, bbox bottom ~225 (airborne, wisps included)
CELL = 2048 / 3


def keyed_rgba() -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / "pose-sheet-shime20-28.webp").convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~226, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    # Despill: cap green at the stronger of red/blue (+small allowance).
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def cell_masks(mask: np.ndarray) -> dict[int, np.ndarray]:
    """Union of sizable components whose centroid falls in each grid cell.

    Keeps detached parts (shime22 wind wisps) with their pose and drops
    specks. Returns {frame: boolean mask} in reading order 20..28.
    """
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    out: dict[int, np.ndarray] = {}
    for idx, frame in enumerate(FRAMES):
        row, col = divmod(idx, 3)
        own = np.zeros_like(mask)
        for label_id in range(1, n + 1):
            if sizes[label_id - 1] < 200:
                continue
            cy, cx = cents[label_id - 1]
            if int(cy // CELL) == row and int(cx // CELL) == col:
                own |= lab == label_id
        assert own.any(), f"no component found for shime{frame}"
        out[frame] = own
    return out


def extract(rgba: np.ndarray, own: np.ndarray) -> tuple[Image.Image, float]:
    """Crop to the pose; also return grip-centre x relative to crop left.

    Grip centre = midpoint of the two overhead glove clusters: dark
    pixels (max channel <110) in the top 90px, eroded 3px so hair
    outlines drop out and only the glove fills remain; the two largest
    clusters are the hands. (A plain top-rows mean is pulled sideways
    by the white ponytail, which reaches almost as high as the hands.)
    """
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    img = Image.fromarray(crop, "RGBA")
    # Feather the keyed edge by 1px to remove green fringe.
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    rgb = rgba[y0:y0 + 90, x0:x1, :3].astype(np.int16)
    dark = (rgb.max(axis=2) < 110) & own[y0:y0 + 90, x0:x1]
    dark = ndimage.binary_erosion(dark, iterations=3)
    lab, n = ndimage.label(dark)
    if n >= 2:
        sizes = ndimage.sum(dark, lab, range(1, n + 1))
        hands = np.argsort(sizes)[::-1][:2] + 1
        grip_x = float(np.mean([np.where(lab == h)[1].mean() for h in hands]))
    else:  # fallback: mean x of the topmost rows
        grip_x = float(np.where(own[y0:y0 + 30, x0:x1])[1].mean())
    return img, grip_x


def place(img: Image.Image, grip_x: float, frame: int) -> Image.Image:
    w, h = round(img.width * SCALE), round(img.height * SCALE)
    img = img.resize((w, h), Image.LANCZOS)
    # Resize resampling can reintroduce green overshoot; despill again.
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if frame in CEILING:
        x = round(CANVAS / 2 - grip_x * SCALE)
        y = 6
    elif frame in FLOOR:
        x = (CANVAS - img.width) // 2
        y = CANVAS - img.height
    else:  # 22 jump, airborne
        x = (CANVAS - img.width) // 2
        y = 225 - img.height
    assert 0 <= x and x + img.width <= CANVAS, f"shime{frame} overflows x={x} w={img.width}"
    assert 0 <= y and y + img.height <= CANVAS, f"shime{frame} overflows y={y} h={img.height}"
    canvas.alpha_composite(img, (x, y))
    return canvas


def green_fringe(img: Image.Image) -> int:
    """Visible pixels whose green exceeds max(r,b) by more than the despill cap."""
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 18)).sum())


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
    names = {20: "creep", 21: "sprawl sleep", 22: "jump",
             23: "ceiling hang", 24: "ceiling swing L", 25: "ceiling swing R",
             26: "sit look up", 27: "sit grumpy", 28: "sit leg-swing"}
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
    out = SRC.parent / "preview-contact-shime20-28.png"
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    masks = cell_masks(mask)
    print(f"uniform SCALE={SCALE}")
    for frame in FRAMES:
        raw, grip_x = extract(rgba, masks[frame])
        out = place(raw, grip_x, frame)
        out.save(OUT / f"shime{frame}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame}.png sheet={raw.width}x{raw.height} "
              f"bbox={bbox} w={bbox[2]-bbox[0]} h={bbox[3]-bbox[1]} "
              f"fringe={green_fringe(out)}")
    contact_sheet()


if __name__ == "__main__":
    main()
