#!/usr/bin/env python3
"""Slice pose-sheet-shime38-46.webp into 256x256 transparent frames 38-46.

Mirrors packs/omen-chibi/src/process_frames_38_46.py: chroma-key +
despill, one uniform SCALE for all 9 frames, bottom-aligned (floor) and
centred on x, except shime43 (airborne run stride) whose bottom sits
at ~248. Sheet is 1600x1600, 3 cols x 3 rows, row-major = shime38..46.

SCALE=0.475 (omen used 0.50): this sheet's clean standing pose
(shime44) is 436px in-sheet, so 0.475 puts standing height at ~207px,
matching the ~209px standing height of the omen packs, and keeps the
widest frame (shime43 run stride + wind swirl, 533px in-sheet) inside
the 256 canvas at ~253px instead of clipping its swirl tips.

Detached motion arcs / wind-wisp fragments (>=60px) are merged into
the frame whose grid cell contains their centroid, instead of being
dropped as in the omen script, so shime41's shake arcs and the loose
wind bits on shime42/43 survive.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
SCALE = 0.475  # standing (shime44, 436px in-sheet) -> ~207px on canvas
CANVAS = 256
FIRST = 38
BOTTOM = {43: 248}  # airborne run stride; all others 256
MIN_FRAGMENT = 60  # px; smaller specks are keying noise, dropped


def keyed_rgba() -> tuple[np.ndarray, np.ndarray]:
    im = np.asarray(Image.open(SRC / "pose-sheet-shime38-46.webp").convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~231, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    # Despill: cap green at the stronger of red/blue (+small allowance;
    # tighter than omen's +18 so the white hair/sash stay neutral).
    g_despilled = np.minimum(g, np.maximum(r, b) + 12.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    mask = green_excess < 60
    return rgba, mask


def components(mask: np.ndarray):
    """Group component label ids by 3x3 grid cell (row-major = 38..46)."""
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    cell = mask.shape[0] / 3.0
    groups: list[list[int]] = [[] for _ in range(9)]
    for label_id in range(1, n + 1):
        if sizes[label_id - 1] < MIN_FRAGMENT:
            continue
        cy, cx = cents[label_id - 1]
        idx = min(int(cy // cell), 2) * 3 + min(int(cx // cell), 2)
        groups[idx].append(label_id)
    for i, group in enumerate(groups):
        if not group:
            raise ValueError(f"no component found for shime{FIRST + i}")
    return lab, groups


def extract(rgba: np.ndarray, lab: np.ndarray, label_ids: list[int]) -> Image.Image:
    own = np.isin(lab, label_ids)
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
    if w > CANVAS or h > CANVAS:
        raise ValueError(f"shime{frame} scaled {w}x{h} exceeds canvas")
    img = img.resize((w, h), Image.LANCZOS)
    # Resize resampling can reintroduce green overshoot; despill again.
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 12)
    img = Image.fromarray(arr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x = (CANVAS - img.width) // 2
    y = BOTTOM.get(frame, CANVAS) - img.height
    canvas.paste(img, (x, y), img)
    return canvas


def fringe_count(img: Image.Image) -> int:
    """Opaque pixels still carrying a green cast (green excess > 30)."""
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 30)).sum())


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
    names = {38: "splat", 39: "on back", 40: "stretch yawn", 41: "shake",
             42: "run crouch", 43: "run stride", 44: "head tilt",
             45: "curled sleep", 46: "wake stretch"}
    for i in range(9):
        frame_no = FIRST + i
        x, y = (i % cols) * CANVAS, (i // cols) * (CANVAS + label_h)
        for cy in range(0, CANVAS, 16):
            for cx in range(0, CANVAS, 16):
                if (cx // 16 + cy // 16) % 2:
                    d.rectangle([x + cx, y + cy, x + cx + 15, y + cy + 15],
                                fill=(204, 204, 204))
        frame = Image.open(OUT / f"shime{frame_no}.png")
        sheet.paste(frame, (x, y), frame)
        d.rectangle([x, y + CANVAS, x + CANVAS - 1, y + CANVAS + label_h - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, y + CANVAS + 4), f"shime{frame_no} {names[frame_no]}",
               fill=(255, 255, 255), font=font)
    out = SRC.parent / "preview-contact-shime38-46.png"
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rgba, mask = keyed_rgba()
    lab, groups = components(mask)
    for i, label_ids in enumerate(groups):
        frame_no = FIRST + i
        raw = extract(rgba, lab, label_ids)
        out = place(raw, frame_no)
        out.save(OUT / f"shime{frame_no}.png")
        bbox = out.getchannel("A").getbbox()
        print(f"shime{frame_no}.png in-sheet={raw.size} parts={len(label_ids)} "
              f"bbox={bbox} w={bbox[2]-bbox[0]} h={bbox[3]-bbox[1]} "
              f"fringe={fringe_count(out)} size={out.size}")
    contact_sheet()


if __name__ == "__main__":
    main()
