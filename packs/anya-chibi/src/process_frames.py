#!/usr/bin/env python3
"""Slice anya-chibi pose sheets into 256x256 transparent frames.

Mirrors yoru/gojo-chibi green key+despill pipeline. Sheets 2048x1152:
1-10 is 5x2, rest 3x3 (sheet_masks keeps a guard that drops a
duplicate bottom-row dangling pose if a regen draws 5+6; swing is
derived from pose 6 anyway); mains (>=20000px) assigned by centroid
grid cell, extras (sparkles 22/44, peanuts 35, motion arcs 41) to
nearest main. Held/swing 5-10 grabbed by stretched pink hair strand
between the horn ornaments, grip pinned (128,12) in all six; swing
7-10 derived by rotating pose-6 raw (-12/+12/-20/+20 deg): body LEFT
of grip in 7/9, RIGHT in 8/10, far ends biggest tilt. Scales:
1-10:0.402 (stand 520px->209); 11-19:0.60; 20-28:0.57; 29-37:0.60;
38-46:0.55 (mind-reading 44: 397px->218; dash trail clips right).
anya-outfit-reference.jpg is never published.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
SWING_ROTATION = {7: -12.0, 8: 12.0, 9: -20.0, 10: 20.0}  # all from pose 6 raw (see main)  # PIL: + = body right
NAMES = {
    1: "stand+peanut", 2: "walk A", 3: "walk B", 4: "fall", 5: "resist A",
    6: "resist B", 7: "swing L", 8: "swing R", 9: "swing far L", 10: "swing far R",
    11: "sit", 12: "climb A", 13: "climb B", 14: "climb C",
    15: "wall hold down", 16: "wall slide", 17: "push-off",
    18: "bounce squash", 19: "recover", 20: "creep", 21: "sprawl sleep",
    22: "jump+sparkles", 23: "ceiling hang", 24: "ceiling swing L",
    25: "ceiling swing R", 26: "sit look up", 27: "sit smug/grumpy",
    28: "sit leg-swing", 29: "sit wave", 30: "edge look down",
    31: "edge leg swing", 32: "edge arm lift", 33: "edge settle",
    34: "peanut bag trot", 35: "peanuts slipping", 36: "pull-up hang",
    37: "climb reach", 38: "splat", 39: "on back", 40: "stretch yawn",
    41: "shake+arcs", 42: "run crouch", 43: "dash+pink trail", 44: "mind-reading",
    45: "sleep+chimera", 46: "wake stretch",
}
# frame -> (sheet, scale)
SHEETS = [
    ("pose-sheet-shime1-10.webp", list(range(1, 11)), 0.402),
    ("pose-sheet-shime11-19.webp", list(range(11, 20)), 0.60),
    ("pose-sheet-shime20-28.webp", list(range(20, 29)), 0.57),
    ("pose-sheet-shime29-37.webp", list(range(29, 38)), 0.60),
    ("pose-sheet-shime38-46.webp", list(range(38, 47)), 0.55),
]
WALL = {12, 13, 14, 15, 16}          # left bbox x=8, bottom=256
CEILING = {23, 24, 25}               # grip centre x=128, top y=6
WINDOWSILL = {30, 31, 32, 33}        # seat line aligned (see SEAT_Y)
SEAT_Y = 168                         # canvas y of the windowsill seat line
TOP_RIGHT = {36: 248, 37: 252}       # grip top y=6, bbox right = value
AIRBORNE = {17, 22}                  # centred, raised bottom
HELD = {5, 6, 7, 8, 9, 10}           # stretched-hair grip near top, centred x
# Held/swing raws include the long hair strand, so scale them up
# (place() caps total height at 240) to match stand head size.
SCALE_OVERRIDE = {5: 0.47, 6: 0.47, 7: 0.47, 8: 0.47, 9: 0.47, 10: 0.47}


def keyed_rgba(name):
    im = np.asarray(Image.open(SRC / name).convert("RGB")).astype(np.float32)
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    green_excess = g - np.maximum(r, b)  # background ~227, character <60
    alpha = np.clip((105.0 - green_excess) / 65.0, 0.0, 1.0)
    g_despilled = np.minimum(g, np.maximum(r, b) + 18.0)
    rgba = np.dstack([r, g_despilled, b, alpha * 255.0]).astype(np.uint8)
    return rgba, green_excess < 60


def sheet_masks(mask, frames):
    """{frame: boolean mask}; mains by row/x order, extras to nearest main."""
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    mains = [i for i in range(n) if sizes[i] >= 20000]
    dropped = set()
    height, width = mask.shape
    if len(frames) == 10 and len(mains) == 11:
        # Generator drew 5 top + 6 bottom dangling poses; drop the
        # bottom-row third duplicate (swing 7-10 derive from pose 6).
        ordered = sorted(mains, key=lambda i: (cents[i][0] // 576,
                                                cents[i][1]))
        dup = ordered[7]
        mains.remove(dup)
        dropped.add(dup)
        mains.sort(key=lambda i: (cents[i][0] // 576, cents[i][1]))
        groups = {f: [m + 1] for f, m in zip(frames, mains)}
        main_cents = [(cents[m][0], cents[m][1]) for m in mains]
        for i in range(n):
            if i in mains or i in dropped or sizes[i] < 200:
                continue
            cy, cx = cents[i]
            j = min(range(len(mains)),
                    key=lambda k: (main_cents[k][0] - cy) ** 2
                    + (main_cents[k][1] - cx) ** 2)
            if (main_cents[j][0] - cy) ** 2 + (main_cents[j][1] - cx) ** 2 > 380 ** 2:
                continue
            groups[frames[j]].append(i + 1)
        return {f: np.isin(lab, lids) for f, lids in groups.items()}
    assert len(mains) == len(frames), (len(mains), frames)
    cols = 5 if len(frames) == 10 else 3
    rows = len(frames) // cols
    def cell(i):
        cy, cx = cents[i]
        return (min(rows - 1, int(cy / (height / rows))) * cols
                + min(cols - 1, int(cx / (width / cols))))
    mains.sort(key=cell)
    assert [cell(i) for i in mains] == list(range(len(frames))), \
        [(frames[k], cell(i)) for k, i in enumerate(mains)]
    groups = {f: [m + 1] for f, m in zip(frames, mains)}
    main_cents = [(cents[m][0], cents[m][1]) for m in mains]
    for i in range(n):
        if i in mains or i in dropped or sizes[i] < 200:
            continue
        cy, cx = cents[i]
        j = min(range(len(mains)),
                key=lambda k: (main_cents[k][0] - cy) ** 2
                + (main_cents[k][1] - cx) ** 2)
        if frames[j] == 46 or (main_cents[j][0] - cy) ** 2 + (main_cents[j][1] - cx) ** 2 > 380 ** 2:
            continue  # stray overflow above wake pose 46
        groups[frames[j]].append(i + 1)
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


def despill(img, cap=18):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + cap)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# Estimated raw-crop y of the seat (hip/edge) line per windowsill frame;
# gripping-hand/hip line per pose, checked on the contact sheet.
SEAT_REL = {30: 268, 31: 262, 32: 272, 33: 268}  # checked vs y=168 line overlay


def place(raw, frame, scale):
    scale = SCALE_OVERRIDE.get(frame, scale)
    img = raw
    if frame in SWING_ROTATION or frame in (5, 6):
        w, h = round(img.width * scale), round(img.height * scale)
        if frame in (5, 6) and h > 240:  # hair-stretch raw would clip feet
            w, h = round(w * 240 / h), 240
        img = despill(img.resize((w, h), Image.LANCZOS))
        a = np.asarray(img.getchannel("A"))
        ys, xs = np.where(a > 40)
        top = ys.min()
        grip = (float(xs[ys <= top + 5].mean()), float(top))
        if frame in SWING_ROTATION:
            big = Image.new("RGBA", (CANVAS * 2, CANVAS * 2), (0, 0, 0, 0))
            big.alpha_composite(img, (CANVAS - round(grip[0]),
                                      CANVAS - round(grip[1])))
            big = big.rotate(SWING_ROTATION[frame], resample=Image.BICUBIC,
                             center=(CANVAS, CANVAS))
            bbox = big.getchannel("A").point(
                lambda v: 255 if v > 40 else 0).getbbox()
            img = big.crop(bbox)
            gx, gy = CANVAS - bbox[0], CANVAS - bbox[1]
            f = min(1.0, 126 / max(gx, 1), 126 / max(img.width - gx, 1),
                    240 / max(img.height - gy, 1))
            if f < 1.0:
                img = img.resize((round(img.width * f),
                                  round(img.height * f)), Image.LANCZOS)
                gx, gy = gx * f, gy * f
            img = despill(img)
            canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
            x = round(CANVAS / 2 - gx)
            y = max(2, round(12 - gy))
            canvas.alpha_composite(img, (x, y))
            print(f"shime{frame}: swing grip at ({x + gx:.0f},{y + gy:.0f})")
            return canvas, None
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        x = max(0, min(round(CANVAS / 2 - grip[0]), CANVAS - w))
        canvas.alpha_composite(img, (x, 12 - round(grip[1])))
        print(f"shime{frame}: held grip at ({x + grip[0]:.0f},12)")
        return canvas, None
    if frame == 43:
        # Dash: keep character at sheet scale, pink trail clips at right edge
        # instead of shrinking the whole frame to fit the trail.
        w, h = round(raw.width * scale), round(raw.height * scale)
        img = despill(raw.resize((w, h), Image.LANCZOS))
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        canvas.paste(img, (2, 248 - h), img)
        return canvas, None
    # Cap any frame that would overflow the canvas (sprawl 21, splat 38).
    scale = min(scale, 252 / raw.width, 250 / raw.height)
    w, h = round(raw.width * scale), round(raw.height * scale)
    img = despill(raw.resize((w, h), Image.LANCZOS))
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    seat = None
    if frame in WALL:
        x, y = 8, CANVAS - h
    elif frame in CEILING:
        # Grip centre = mean x of opaque pixels in the top 12 scaled rows
        # (the two overhead hands; head sits lower).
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
        raw_cache = {}
        for frame in frames:
            raw = extract(rgba, masks[frame], frame)
            raw_cache[frame] = raw
            if frame in SWING_ROTATION:
                # Derive swing set from pose 6 raw (vertical dangling) so
                # direction, grip and size are uniform across 7-10.
                raw = raw_cache[6]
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
