#!/usr/bin/env python3
"""Validate a Hanami-importable classic Shimeji pack (ZIP or folder).

No third-party dependencies. This checks the parts Hanami's importer cares about:
shime<N>.png naming, required frames, shared canvas size, PNG validity, alpha,
and Hanami's size caps. Visual QA (identity, anchors, halo) is still human/agent work.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

FRAME_RE = re.compile(r"^shime(\d{1,3})\.png$", re.IGNORECASE)
REQUIRED = set(range(1, 11))
FULL = set(range(1, 47))
MAX_PNG_BYTES = 2 * 1024 * 1024
MAX_PACK_BYTES = 40 * 1024 * 1024
MAX_FRAME_SIZE = 1024
MAX_ZIP_ENTRIES = 2000


def png_info(data: bytes) -> tuple[int, int, bool]:
    """Return (width, height, has_alpha) for a PNG, or raise ValueError."""
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos = 8
    width = height = None
    has_alpha = False
    seen_idat = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos : pos + 4])[0]
        kind = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        if len(chunk) != length:
            raise ValueError("truncated PNG chunk")
        if kind == b"IHDR":
            if length < 13:
                raise ValueError("bad IHDR")
            width, height = struct.unpack(">II", chunk[:8])
            color_type = chunk[9]
            has_alpha = color_type in (4, 6)
        elif kind == b"tRNS":
            has_alpha = True
        elif kind == b"IDAT":
            seen_idat = True
        elif kind == b"IEND":
            break
        pos += 12 + length
    if not width or not height or not seen_idat:
        raise ValueError("incomplete PNG")
    return width, height, has_alpha


def collect_from_zip(path: Path) -> tuple[dict[str, dict[int, bytes]], list[str], list[str]]:
    groups: dict[str, dict[int, bytes]] = {}
    mappings: list[str] = []
    errors: list[str] = []
    try:
        with zipfile.ZipFile(path) as zf:
            infos = zf.infolist()
            if len(infos) > MAX_ZIP_ENTRIES:
                errors.append(f"zip has {len(infos)} entries; Hanami looks at at most {MAX_ZIP_ENTRIES}")
            for info in infos[:MAX_ZIP_ENTRIES]:
                name = info.filename.replace("\\", "/")
                parts = [p for p in name.split("/") if p not in ("", ".")]
                if name.startswith("/") or ".." in parts or ":" in parts[0] if parts else False:
                    errors.append(f"unsafe zip entry path: {info.filename}")
                    continue
                base = parts[-1] if parts else ""
                if base.lower() == "hanami-pet.json":
                    try:
                        json.loads(zf.read(info).decode("utf-8"))
                        mappings.append(name)
                    except Exception as exc:  # noqa: BLE001 - report as validation error
                        errors.append(f"{name} is not valid JSON: {exc}")
                    continue
                match = FRAME_RE.match(base)
                if not match:
                    continue
                number = int(match.group(1))
                if not 1 <= number <= 46:
                    continue
                group = "/".join(parts[:-1])
                groups.setdefault(group, {})[number] = zf.read(info)
    except zipfile.BadZipFile:
        errors.append("not a readable zip file")
    return groups, mappings, errors


def collect_from_folder(path: Path) -> tuple[dict[str, dict[int, bytes]], list[str], list[str]]:
    groups: dict[str, dict[int, bytes]] = {}
    mappings: list[str] = []
    errors: list[str] = []
    for file in path.rglob("*"):
        if not file.is_file():
            continue
        if file.name.lower() == "hanami-pet.json":
            try:
                json.loads(file.read_text(encoding="utf-8"))
                mappings.append(str(file.relative_to(path)))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{file.relative_to(path)} is not valid JSON: {exc}")
            continue
        match = FRAME_RE.match(file.name)
        if not match:
            continue
        number = int(match.group(1))
        if 1 <= number <= 46:
            group = str(file.parent.relative_to(path))
            groups.setdefault(group, {})[number] = file.read_bytes()
    return groups, mappings, errors


def validate(path: Path, require_full: bool) -> dict:
    if path.is_dir():
        groups, mappings, errors = collect_from_folder(path)
    elif path.suffix.lower() == ".zip":
        groups, mappings, errors = collect_from_zip(path)
    else:
        return {"ok": False, "errors": ["expected a .zip file or a folder"], "warnings": []}

    if not groups:
        errors.append("no shime<N>.png frames found")
        return {"ok": False, "errors": errors, "warnings": []}

    # Hanami can import several characters from one zip; validate the strongest group
    # and warn about the rest so a stray preview folder does not hide the real pack.
    group_name, frames = max(groups.items(), key=lambda item: (len(REQUIRED & item[1].keys()), len(item[1])))
    warnings: list[str] = []
    if len(groups) > 1:
        warnings.append(f"found {len(groups)} frame groups; validated '{group_name or '.'}'")
    if mappings:
        warnings.append(f"custom mapping present: {', '.join(mappings)}")

    missing_required = sorted(REQUIRED - frames.keys())
    if missing_required:
        errors.append("missing required frames: " + ", ".join(f"shime{n}" for n in missing_required))
    missing_full = sorted(FULL - frames.keys())
    if missing_full:
        message = "not a full 46-frame pack; missing: " + ", ".join(f"shime{n}" for n in missing_full)
        (errors if require_full else warnings).append(message)

    total = sum(len(data) for data in frames.values())
    if total > MAX_PACK_BYTES:
        errors.append(f"frames total {total} bytes, over Hanami's {MAX_PACK_BYTES} byte cap")

    sizes: dict[tuple[int, int], list[int]] = {}
    for number, data in sorted(frames.items()):
        if len(data) > MAX_PNG_BYTES:
            errors.append(f"shime{number}.png is over Hanami's 2 MB per-frame cap")
        try:
            width, height, has_alpha = png_info(data)
        except ValueError as exc:
            errors.append(f"shime{number}.png: {exc}")
            continue
        if width > MAX_FRAME_SIZE or height > MAX_FRAME_SIZE:
            errors.append(f"shime{number}.png is {width}x{height}, over {MAX_FRAME_SIZE}x{MAX_FRAME_SIZE}")
        if not has_alpha:
            warnings.append(f"shime{number}.png has no alpha channel/transparency")
        sizes.setdefault((width, height), []).append(number)
    if len(sizes) > 1:
        errors.append("frames are not all the same size: " + "; ".join(f"{w}x{h}: {nums}" for (w, h), nums in sizes.items()))

    frame_numbers = sorted(frames)
    capabilities = {
        "climb": {12, 13, 14}.issubset(frames),
        "ceiling": {23, 24, 25}.issubset(frames),
        "sit": 11 in frames,
        "sleep": 21 in frames,
    }
    return {
        "ok": not errors,
        "group": group_name,
        "frames": frame_numbers,
        "frameSize": ({"width": next(iter(sizes))[0], "height": next(iter(sizes))[1]} if len(sizes) == 1 else None),
        "capabilities": capabilities,
        "sizeBytes": total,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--full", action="store_true", help="require all 46 classic frames")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()

    result = validate(args.path, require_full=args.full)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("OK" if result["ok"] else "INVALID")
        if result.get("frames"):
            print(f"frames: {len(result['frames'])} ({result['frames'][0]}-{result['frames'][-1]})")
        if result.get("frameSize"):
            print(f"frame size: {result['frameSize']['width']}x{result['frameSize']['height']}")
        if result.get("capabilities"):
            print("capabilities: " + ", ".join(k for k, v in result["capabilities"].items() if v) or "capabilities: walk only")
        for warning in result.get("warnings", []):
            print(f"warning: {warning}")
        for error in result.get("errors", []):
            print(f"error: {error}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
