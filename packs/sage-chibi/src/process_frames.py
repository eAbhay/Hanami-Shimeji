#!/usr/bin/env python3
"""Slice the five sage-chibi pose sheets into 256x256 transparent frames.

Mirrors the jett-chibi pipeline (chroma-key flat green, despill, connected
components, one uniform scale per sheet, per-pose-group anchors) in a single
script. Sheet 1-10 came back as 4 figures on the top row (stand/walk/walk/
fall) and 6 on the bottom (resist x2, swing x4), so it is ordered by row
band rather than a 5x2 grid; the other sheets are 3x3 grids assigned by
centroid cell so detached orbs/swirls stay with their pose.

Uniform scales (standing ~209px where the sheet allows): 1-10: 0.397
(stand 527px in-sheet); 11-19: 0.426 (recover 491px); 20-28: 0.33 (ceiling
hang 712px -> 235px, sprawl 761px wide -> 251px; sits land ~150px, smaller
than other sheets); 29-37: 0.35 (orb trot incl. swirl 703px -> 246px,
windowsill sits ~190-215px); 38-46: 0.36 (stand 547px -> 197px) with the
dash (43) additionally capped to 250px wide. Teal-blue trim/orbs have
b close to g, so the +18 despill cap only shifts them slightly bluer.
Working material only; sage-outfit-reference.jpg is never published.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
SWING_ROTATION = {7: -8.0, 8: -3.0, 9: 3.0, 10: 8.0}
NAMES = {
    1: "stand", 2: "walk A", 3: "walk B", 4: "fall", 5: "resist A",
    6: "resist B", 7: "swing L", 8: "swing cL", 9: "swing cR", 10: "swing R",
    11: "sit", 12: "climb A", 13: "climb B", 14: "climb C",
    15: "wall hold down", 16: "wall slide", 17: "push-off",
    18: "bounce squash", 19: "recover", 20: "creep", 21: "sprawl sleep",
    22: "jump", 23: "ceiling hang", 24: "ceiling swing L",
    25: "ceiling swing R", 26: "sit look up", 27: "sit grumpy",
    28: "sit leg-swing", 29: "sit wave", 30: "edge look down",
    31: "edge leg swing", 32: "edge arm lift", 33: "edge settle",
    34: "orb trot", 35: "orb slipping", 36: "pull-up hang",
    37: "climb reach", 38: "splat", 39: "on back", 40: "stretch yawn",
    41: "shake", 42: "run crouch", 43: "dash stride", 44: "head tilt",
    45: "curled sleep", 46: "wake stretch",
}
# frame -> (sheet, scale)
SHEETS = [
    ("pose-sheet-shime1-10.webp", list(range(1, 11)), 0.397),
    ("pose-sheet-shime11-19.webp", list(range(11, 20)), 0.426),
    ("pose-sheet-shime20-28.webp", list(range(20, 29)), 0.33),
    ("pose-sheet-shime29-37.webp", list(range(29, 38)), 0.35),
    ("pose-sheet-shime38-46.webp", list(range(38, 47)), 0.36),
]
WALL = {12, 13, 14, 15, 16}          # left bbox x=8, bottom=256
CEILING = {23, 24, 25}               # grip centre x=128, top y=6
WINDOWSILL = {30, 31, 32, 33}        # seat line aligned (see SEAT_Y)
SEAT_Y = 168                         # canvas y of the windowsill seat line
TOP_RIGHT = {36: 248, 37: 252}       # grip top y=6, bbox right = value
AIRBORNE = {17, 22}                  # centred, raised bottom
HELD = {5, 6, 7, 8, 9, 10}           # ponytail grip near top, centred x


def keyed_rgba(name):
    im = np.asarray(Image.open(SRC / name).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~227, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    return rgba, green_excess < 60


def sheet_masks(mask, frames):
    """{frame: boolean mask} grouping sizable components per pose."""
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    groups = {f: [] for f in frames}
    if len(frames) == 10:  # 4 on top row, 6 on bottom row
        big = [i + 1 for i in range(n) if sizes[i] >= 1000]
        top = sorted([l for l in big if cents[l - 1][0] < 640],
                     key=lambda l: cents[l - 1][1])
        bot = sorted([l for l in big if cents[l - 1][0] >= 640],
                     key=lambda l: cents[l - 1][1])
        assert len(top) == 4 and len(bot) == 6, (len(top), len(bot))
        for frame, lid in zip(frames, top + bot):
            groups[frame] = [lid]
    else:  # 3x3 grid cells by centroid; keeps detached orbs/swirls
        cell = mask.shape[0] / 3.0
        for i in range(n):
            if sizes[i] < 200:
                continue
            cy, cx = cents[i]
            idx = min(int(cy // cell), 2) * 3 + min(int(cx // cell), 2)
            groups[frames[idx]].append(i + 1)
    return {f: np.isin(lab, lids) for f, lids in groups.items()}


def extract(rgba, own, frame):
    keep = ndimage.binary_dilation(own, iterations=2)
    ys, xs = np.where(own)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    crop = rgba[y0:y1, x0:x1].copy()
    crop[~keep[y0:y1, x0:x1], 3] = 0
    if frame in WALL:
        # Clear the drawn wall line: near-full-height columns at left edge.
        occupancy = own[y0:y1, x0:x0 + 12].sum(axis=0)
        line_cols = np.where(occupancy > 0.65 * (y1 - y0))[0]
        if len(line_cols):
            crop[:, :line_cols.max() + 1, 3] = 0
            print(f"shime{frame}: cleared wall-line cols 0..{line_cols.max()}")
    if frame in CEILING or frame in TOP_RIGHT:
        # Clear the drawn ceiling/bar line: wide thin rows at the very top.
        occupancy = own[y0:y0 + 8, x0:x1].sum(axis=1)
        line_rows = np.where(occupancy > 0.5 * (x1 - x0))[0]
        if len(line_rows):
            crop[:line_rows.max() + 1, :, 3] = 0
            print(f"shime{frame}: cleared ceiling-line rows 0..{line_rows.max()}")
    img = Image.fromarray(crop, "RGBA")
    bbox = img.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    img = img.crop(bbox)
    a = img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6))
    img.putalpha(a)
    return img


def despill(img):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# Measured raw-crop y of the seat (hip/edge) line per windowsill frame;
# dark-pixel proxies fail here because the ponytail dominates every row.
SEAT_REL = {30: 449, 31: 447, 32: 430, 33: 444}


def place(raw, frame, scale):
    img = raw
    if frame in SWING_ROTATION:
        w, h = round(img.width * scale), round(img.height * scale)
        img = img.resize((w, h), Image.LANCZOS)
        a = np.asarray(img.getchannel("A"))
        ys, xs = np.where(a > 40)
        grip = (float(xs[ys.argmin()]), float(ys.min()))
        big = Image.new("RGBA", (CANVAS * 2, CANVAS * 2), (0, 0, 0, 0))
        big.alpha_composite(img, (CANVAS - round(grip[0]),
                                  CANVAS - round(grip[1])))
        big = big.rotate(SWING_ROTATION[frame], resample=Image.BICUBIC,
                         center=(CANVAS, CANVAS))
        img = big.crop(big.getchannel("A").getbbox())
        f = min(252 / img.width, 232 / img.height)
        if f < 1.0:
            img = img.resize((round(img.width * f), round(img.height * f)),
                             Image.LANCZOS)
        img = despill(img)
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        canvas.alpha_composite(img, ((CANVAS - img.width) // 2, 4))
        return canvas, None
    # Cap any frame that would overflow the canvas (dash 43, sprawl 21).
    scale = min(scale, 252 / raw.width, 250 / raw.height)
    w, h = round(raw.width * scale), round(raw.height * scale)
    img = despill(raw.resize((w, h), Image.LANCZOS))
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    seat = None
    if frame in WALL:
        x, y = 8, CANVAS - h
    elif frame in CEILING:
        # Grip centre = mean x of opaque pixels in the top 12 scaled rows
        # (the two overhead hands; ponytail/head sit lower).
        a = np.asarray(img.getchannel("A"))
        top_xs = np.where(a[:12] > 40)[1]
        grip_x = float(top_xs.mean()) if len(top_xs) else w / 2
        x, y = round(CANVAS / 2 - grip_x), 6
        x = max(0, min(x, CANVAS - w))
    elif frame in WINDOWSILL:
        seat = SEAT_REL[frame]
        x = (CANVAS - w) // 2
        y = SEAT_Y - round(seat * scale)
        y = max(0, min(y, CANVAS - h))
    elif frame in TOP_RIGHT:
        x, y = TOP_RIGHT[frame] - w, 6
    elif frame in HELD:
        x, y = (CANVAS - w) // 2, 4
    elif frame in AIRBORNE:
        x, y = (CANVAS - w) // 2, (CANVAS - h) // 2
    elif frame == 43:
        x, y = (CANVAS - w) // 2, 248 - h
    else:  # floor anchor 128,256
        x, y = (CANVAS - w) // 2, CANVAS - h
    canvas.alpha_composite(img, (x, y))
    return canvas, seat


def fringe(img):
    a = np.asarray(img).astype(np.int16)
    excess = a[:, :, 1] - np.maximum(a[:, :, 0], a[:, :, 2])
    return int(((a[:, :, 3] > 40) & (excess > 30)).sum())


def contact_sheet(frames, cols, out_name):
    label_h = 26
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * CANVAS, rows * (CANVAS + label_h)),
                      (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for i, frame in enumerate(frames):
        x = (i % cols) * CANVAS
        y = (i // cols) * (CANVAS + label_h)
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
    out = SRC.parent / out_name
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def main():
    OUT.mkdir(exist_ok=True)
    for sheet_name, frames, scale in SHEETS:
        rgba, mask = keyed_rgba(sheet_name)
        masks = sheet_masks(mask, frames)
        print(f"{sheet_name} scale={scale}")
        for frame in frames:
            raw = extract(rgba, masks[frame], frame)
            out, seat = place(raw, frame, scale)
            out.save(OUT / f"shime{frame}.png")
            bbox = out.getchannel("A").getbbox()
            print(f"shime{frame}.png raw={raw.size} bbox={bbox} "
                  f"w={bbox[2]-bbox[0]} h={bbox[3]-bbox[1]} "
                  f"seat_raw={seat} fringe={fringe(out)}")
    contact_sheet(list(range(1, 11)), 5, "preview-contact-sheet.png")
    contact_sheet(list(range(11, 20)), 3, "preview-contact-shime11-19.png")
    contact_sheet(list(range(20, 29)), 3, "preview-contact-shime20-28.png")
    contact_sheet(list(range(29, 38)), 3, "preview-contact-shime29-37.png")
    contact_sheet(list(range(38, 47)), 3, "preview-contact-shime38-46.png")


if __name__ == "__main__":
    main()
