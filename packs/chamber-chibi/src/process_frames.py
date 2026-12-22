#!/usr/bin/env python3
"""Slice the five chamber-chibi pose sheets into 256x256 transparent frames.

Mirrors the reyna-chibi pipeline (chroma-key flat green, despill, one uniform
scale per sheet, per-pose-group anchors). Sheet 1-10 is a 5x2 grid; the rest
are 3x3 but generated pose centres drift, so main bodies (components >=20000px)
are assigned by row cluster then x order, and detached extras (gold card/
swirl/trail, motion arcs) go to the nearest main body. Sheet 29-37 generated
one extra duplicate windowsill sit (row 2, second pose), dropped here.
Swing rotation enforces the PACK-FORMAT direction rule: body hangs LEFT of
the grip in shime7/9, RIGHT in shime8/10, far ends 9/10 biggest tilt, grip
pinned at x=128 near the top in all held frames 5-10.
Uniform scales (standing ~209px): 1-10: 0.47 (stand 444px); 11-19: 0.60
(recover 333px); 20-28: 0.50 (ceiling hang 501px, sits smaller); 29-37: 0.54
(anchor trot 398px); 38-46: 0.60 (stretch 344px, dash capped by width).
Working material only; chamber-outfit-reference.webp is never published.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

SRC = Path(__file__).parent
OUT = SRC / "frames"
CANVAS = 256
SWING_ROTATION = {7: -10.0, 8: 10.0, 9: -14.0, 10: 22.0}  # all from pose 7 raw (see main)  # PIL: + = body right
NAMES = {
    1: "stand", 2: "walk A", 3: "walk B", 4: "fall", 5: "resist A",
    6: "resist B", 7: "swing L", 8: "swing R", 9: "swing far L", 10: "swing far R",
    11: "sit", 12: "climb A", 13: "climb B", 14: "climb C",
    15: "wall hold down", 16: "wall slide", 17: "push-off",
    18: "bounce squash", 19: "recover", 20: "creep", 21: "sprawl sleep",
    22: "jump", 23: "ceiling hang", 24: "ceiling swing L",
    25: "ceiling swing R", 26: "sit look up", 27: "sit grumpy",
    28: "sit leg-swing", 29: "sit wave", 30: "edge look down",
    31: "edge leg swing", 32: "edge arm lift", 33: "edge settle",
    34: "gold anchor trot", 35: "anchor slipping", 36: "pull-up hang",
    37: "climb reach", 38: "splat", 39: "on back", 40: "stretch yawn",
    41: "shake", 42: "run crouch", 43: "dash stride", 44: "head tilt",
    45: "curled sleep", 46: "wake stretch",
}
# frame -> (sheet, scale)
SHEETS = [
    ("pose-sheet-shime1-10.webp", list(range(1, 11)), 0.47),
    ("pose-sheet-shime11-19.webp", list(range(11, 20)), 0.60),
    ("pose-sheet-shime20-28.webp", list(range(20, 29)), 0.50),
    ("pose-sheet-shime29-37.webp", list(range(29, 38)), 0.54),
    ("pose-sheet-shime38-46.webp", list(range(38, 47)), 0.60),
]
WALL = {12, 13, 14, 15, 16}          # left bbox x=8, bottom=256
CEILING = {23, 24, 25}               # grip centre x=128, top y=6
WINDOWSILL = {30, 31, 32, 33}        # seat line aligned (see SEAT_Y)
SEAT_Y = 168                         # canvas y of the windowsill seat line
TOP_RIGHT = {36: 248, 37: 252}       # grip top y=6, bbox right = value
AIRBORNE = {17, 22}                  # centred, raised bottom
HELD = {5, 6, 7, 8, 9, 10}           # stretched-hair grip near top, centred x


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
    mains.sort(key=lambda i: (round(cents[i][0] / 300), cents[i][1]))
    dropped = set()
    if len(mains) == len(frames) + 1 and frames[0] == 29:
        dropped = {mains.pop(4)}  # extra duplicate windowsill sit
        print(f"sheet 29-37: dropped extra pose at cx={cents[next(iter(dropped))][1]:.0f}")
    assert len(mains) == len(frames), (len(mains), frames)
    groups = {f: [m + 1] for f, m in zip(frames, mains)}
    main_cents = [(cents[m][0], cents[m][1]) for m in mains]
    for i in range(n):
        if i in mains or i in dropped or sizes[i] < 200:
            continue
        cy, cx = cents[i]
        j = min(range(len(mains)),
                key=lambda k: (main_cents[k][0] - cy) ** 2
                + (main_cents[k][1] - cx) ** 2)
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


def despill(img):
    arr = np.asarray(img).astype(np.int16)
    arr[:, :, 1] = np.minimum(arr[:, :, 1],
                              np.maximum(arr[:, :, 0], arr[:, :, 2]) + 18)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# Estimated raw-crop y of the seat (hip/edge) line per windowsill frame;
# gripping-hand/hip line per pose, checked on the contact sheet.
SEAT_REL = {30: 232, 31: 212, 32: 212, 33: 232}


def place(raw, frame, scale):
    img = raw
    if frame in SWING_ROTATION or frame in (5, 6):
        w, h = round(img.width * scale), round(img.height * scale)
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
            y = max(2, round(16 - gy))
            canvas.alpha_composite(img, (x, y))
            print(f"shime{frame}: swing grip at ({x + gx:.0f},{y + gy:.0f})")
            return canvas, None
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        x = max(0, min(round(CANVAS / 2 - grip[0]), CANVAS - w))
        canvas.alpha_composite(img, (x, 8 - round(grip[1])))
        print(f"shime{frame}: held grip at ({x + grip[0]:.0f},8)")
        return canvas, None
    if frame == 43:
        # Dash: keep character at sheet scale, gold trail clips at right edge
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
            if frame in SWING_ROTATION and frame != 7:
                # Generated 8-10 tilt/size were inconsistent (9 shrank to
                # h=149 when pinned); derive swing set from pose 7 raw so
                # direction, grip and size are uniform across 7-10.
                raw = raw_cache[7]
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
