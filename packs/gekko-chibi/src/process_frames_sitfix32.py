#!/usr/bin/env python3
"""Sit-on-edge fix: replace shime32 only (owner change request 2026-12-23).

Old shime32 had legs kicked back with one arm raised behind his head,
reading as falling off the sill. New pose (src/pose-fix-shime32-sit.webp,
magenta screen, Gekko alone): seated side-profile facing left, both arms
down gripping the sill beside his hips like shime30/33, legs swung back
under the seat, knees bent, feet tucked down-back. Magenta key + despill
as in process_frames_walkfix2.py. Scaled to 196px tall (shime30/33 are 208/213 tall;
tucked legs keep the head/torso at neighbour scale), top y=34 matching shime30/33 head line, bbox centred
x=128 so the seat stays on the 128,168 sitDangle anchor. Wingman sit
sprite composited at the process_revision.py placement for 32
(centre 52, bottom 186, h 48). Gekko-only body also written to
src/frames-base/ so a process_revision.py re-run keeps the fix.
Old frame backed up as src/frames/shime32-pre-sitfix.png.
"""
import shutil
from pathlib import Path

from PIL import Image

from process_frames_walkfix2 import despill, extract, keyed

SRC = Path(__file__).parent
FRAMES = SRC / "frames"
BASE = SRC / "frames-base"
CANVAS = 256
TARGET_H = 210
TOP = 34
WINGMAN = (52, 186, 48)  # cx, bottom, h (process_revision.py frame 32)


def main():
    backup = FRAMES / "shime32-pre-sitfix.png"
    if not backup.exists():
        shutil.copy2(FRAMES / "shime32.png", backup)
    rgba, mask = keyed(SRC / "pose-fix-shime32-sit.webp")
    raw = extract(rgba, mask)
    w = round(raw.width * TARGET_H / raw.height)
    img = despill(raw.resize((w, TARGET_H), Image.LANCZOS))
    body = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    body.alpha_composite(img, (round(128 - w / 2), TOP))
    body.save(BASE / "shime32.png")  # revision base = Gekko only
    canvas = body.copy()
    sit = Image.open(SRC / "pet-sprites" / "sit.png").convert("RGBA")
    cx, bottom, h = WINGMAN
    sprite = sit.resize((round(sit.width * h / sit.height), h), Image.LANCZOS)
    canvas.alpha_composite(sprite, (cx - sprite.width // 2, bottom - sprite.height))
    canvas.save(FRAMES / "shime32.png")
    print(f"shime32: raw={raw.size} body_w={w} "
          f"bbox={canvas.getchannel('A').getbbox()}")


if __name__ == "__main__":
    main()
