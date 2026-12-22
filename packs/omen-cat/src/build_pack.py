#!/usr/bin/env python3
"""Assemble the omen-cat pack: contact sheets, preview GIF, release ZIP.

Reads src/frames/shime1.png..shime46.png (Stage 1 + Stage 2 pipelines).
Writes:
- preview-contact-shime{11-19,20-28,29-37,38-46}.png (group QA sheets)
- preview-contact-sheet-full.png (all 46 frames, labelled)
- preview.gif (walk cycle + sit/wool-ball idle + wave)
- dist/Omen-Cat.zip with img/Omen Cat/shime1..46.png + hanami-pet.json

hanami-pet.json declares custom anchors where this cat's geometry differs
from classic Shimeji-ee: ceiling grip at (128,8) instead of (128,96) so the
fully-stretched dangling cat keeps ~87-91% size; windowsill-sit seat row
(188) instead of 224 so the hanging tail fits at uniform scale; wall grip
at x=24 (paws at the left edge, body outside the wall). Animations left
out use Hanami's default table; jump/sitDangle are defined explicitly
because Hanami falls back to fall/sit for those when a pack maps anything.
"""
import hashlib
import io
import json
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PACK = Path(__file__).parent.parent
FRAMES = PACK / "src" / "frames"
CANVAS = 256
LABEL_H = 26


def font(size=18):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def checker(w, h, cell=16):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            if (x // cell + y // cell) % 2:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=(204, 204, 204))
    return im


def contact_sheet(frames, cols, out):
    rows = (len(frames) + cols - 1) // cols
    sheet = checker(cols * CANVAS, rows * (CANVAS + LABEL_H))
    d = ImageDraw.Draw(sheet)
    f = font()
    for i, n in enumerate(frames):
        x, y = (i % cols) * CANVAS, (i // cols) * (CANVAS + LABEL_H)
        sheet.paste(Image.open(FRAMES / f"shime{n}.png"), (x, y),
                    Image.open(FRAMES / f"shime{n}.png"))
        d.rectangle([x, y + CANVAS, x + CANVAS - 1, y + CANVAS + LABEL_H - 1],
                    fill=(24, 20, 36))
        d.text((x + 8, y + CANVAS + 4), f"shime{n}", fill=(255, 255, 255), font=f)
    sheet.save(out, optimize=True)
    print(f"contact sheet: {out} {sheet.size}")


def preview_gif(out):
    bg = (38, 32, 54)  # deep violet, slits/cape read well
    seq = ([(1, 160), (2, 160), (1, 160), (3, 160)] * 3
           + [(11, 700), (26, 700), (11, 500), (29, 450), (11, 700)])
    imgs, durations = [], []
    for n, ms in seq:
        frame = Image.new("RGB", (CANVAS, CANVAS), bg)
        im = Image.open(FRAMES / f"shime{n}.png")
        frame.paste(im, (0, 0), im)
        imgs.append(frame)
        durations.append(ms)
    imgs[0].save(out, save_all=True, append_images=imgs[1:],
                 duration=durations, loop=0, optimize=True)
    print(f"preview gif: {out} {out.stat().st_size} bytes, {len(imgs)} frames")


def pose(frame, ticks, ax, ay, vx=0, vy=0):
    return {"frame": frame, "ticks": ticks, "anchorX": ax, "anchorY": ay,
            "vx": vx, "vy": vy}


def hanami_pet_json():
    climb_wall = [(14, 16, 0, 0), (14, 4, 0, -1), (12, 4, 0, -1), (13, 4, 0, -1),
                  (13, 16, 0, 0), (13, 4, 0, -2), (12, 4, 0, -2), (14, 4, 0, -2)]
    climb_wall_down = [(f, t, vx, -vy) for f, t, vx, vy in climb_wall]
    climb_ceiling = [(25, 16, 0, 0), (25, 4, -1, 0), (23, 4, -1, 0), (24, 4, -1, 0),
                     (24, 16, 0, 0), (24, 4, -2, 0), (23, 4, -2, 0), (25, 4, -2, 0)]
    mapping = {
        "imagePixels": True,
        # Pack size factor: frames are default (100%) size in-canvas;
        # Hanami applies this scale on top of stand-height normalisation
        # so the cat renders at 40% of a humanoid pet (v1.0.2+).
        "scale": 0.4,
        "swing": [9, 7, 1, 8, 10],
        "animations": {
            "grabWall": [pose(13, 250, 24, 256)],
            "climbWallUp": [pose(f, t, 24, 256, vx, vy) for f, t, vx, vy in climb_wall],
            "climbWallDown": [pose(f, t, 24, 256, vx, vy) for f, t, vx, vy in climb_wall_down],
            "grabCeiling": [pose(23, 250, 128, 8)],
            "climbCeiling": [pose(f, t, 128, 8, vx, vy) for f, t, vx, vy in climb_ceiling],
            "jump": [pose(22, 250, 128, 256)],
            "sitDangle": [pose(30, 20, 128, 188), pose(31, 5, 128, 188),
                          pose(32, 15, 128, 182), pose(31, 5, 128, 188),
                          pose(33, 15, 128, 188)],
            "sleep": [pose(45, 250, 128, 256)],
            "wave": [pose(29, 25, 128, 256)],
            "fidget1": [pose(40, 25, 128, 256)],
            "fidget2": [pose(41, 20, 128, 256)],
            "fidget3": [pose(42, 25, 128, 256)],
            "fidget4": [pose(46, 25, 128, 256)],
        },
    }
    return json.dumps(mapping, indent=2) + "\n"


def build_zip(out):
    out.parent.mkdir(exist_ok=True)
    date = (2026, 12, 21, 0, 0, 0)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for n in range(1, 47):
            info = zipfile.ZipInfo(f"img/Omen Cat/shime{n}.png", date)
            info.create_system = 0  # pin: ZIP bytes identical on Windows/Linux/CI
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, (FRAMES / f"shime{n}.png").read_bytes())
        info = zipfile.ZipInfo("img/Omen Cat/hanami-pet.json", date)
        info.create_system = 0  # pin: ZIP bytes identical on Windows/Linux/CI
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, hanami_pet_json())
    data = out.read_bytes()
    print(f"zip: {out} {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()}")


def main():
    for lo in (11, 20, 29, 38):
        contact_sheet(list(range(lo, lo + 9)), 3,
                      PACK / f"preview-contact-shime{lo}-{lo + 8}.png")
    contact_sheet(list(range(1, 47)), 8, PACK / "preview-contact-sheet-full.png")
    preview_gif(PACK / "preview.gif")
    still = Image.new("RGB", (CANVAS, CANVAS), (38, 32, 54))
    sit = Image.open(FRAMES / "shime11.png")
    still.paste(sit, (0, 0), sit)
    still.save(PACK / "preview.png", optimize=True)
    print(f"preview png: {PACK / 'preview.png'}")
    build_zip(PACK / "dist" / "Omen-Cat.zip")


if __name__ == "__main__":
    main()
