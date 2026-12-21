#!/usr/bin/env python3
"""Validate data/catalog.json and packs/*/pack.json without third-party deps."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHA_RE = re.compile(r"^[a-f0-9]{64}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
REQUIRED_PACK_FIELDS = {
    "schemaVersion", "slug", "name", "description", "author", "character",
    "licence", "attribution", "version", "frameSize", "frames",
    "capabilities", "preview", "download", "tags", "publishedAt",
}


def load_json(path: Path, errors: list[str]):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        errors.append(f"missing {path.relative_to(ROOT)}")
    except json.JSONDecodeError as exc:
        errors.append(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")
    return None


def validate_pack(pack: dict, where: str, errors: list[str]) -> None:
    missing = REQUIRED_PACK_FIELDS - pack.keys()
    if missing:
        errors.append(f"{where}: missing fields {sorted(missing)}")
        return
    if pack["schemaVersion"] != 1:
        errors.append(f"{where}: schemaVersion must be 1")
    if not SLUG_RE.match(str(pack["slug"])):
        errors.append(f"{where}: slug must be lowercase kebab-case")
    if not VERSION_RE.match(str(pack["version"])):
        errors.append(f"{where}: version must be semver-like")
    frames = pack["frames"]
    if not isinstance(frames, list) or len(frames) != len(set(frames)) or not set(range(1, 11)).issubset(frames):
        errors.append(f"{where}: frames must be unique and include required frames 1-10")
    if any(not isinstance(n, int) or not 1 <= n <= 46 for n in frames):
        errors.append(f"{where}: frames must be integers from 1 to 46")
    expected_caps = {
        "climb": {12, 13, 14}.issubset(frames),
        "ceiling": {23, 24, 25}.issubset(frames),
        "sit": 11 in frames,
        "sleep": 21 in frames,
    }
    if pack["capabilities"] != expected_caps:
        errors.append(f"{where}: capabilities {pack['capabilities']} do not match frames; expected {expected_caps}")
    download = pack["download"]
    if not str(download.get("url", "")).startswith("https://"):
        errors.append(f"{where}: download.url must be https")
    if not SHA_RE.match(str(download.get("sha256", ""))):
        errors.append(f"{where}: download.sha256 must be 64 lowercase hex characters")
    if not isinstance(download.get("sizeBytes"), int) or not 1 <= download["sizeBytes"] <= 40 * 1024 * 1024:
        errors.append(f"{where}: download.sizeBytes must be within Hanami's 40 MB cap")
    for field in ("author", "character", "licence"):
        if not isinstance(pack[field], dict) or not pack[field]:
            errors.append(f"{where}: {field} must be a non-empty object")
    if not str(pack["attribution"]).strip():
        errors.append(f"{where}: attribution must not be empty")


def main() -> int:
    errors: list[str] = []
    catalog = load_json(ROOT / "data" / "catalog.json", errors)
    pack_files = sorted((ROOT / "packs").glob("*/pack.json"))
    packs_by_slug: dict[str, dict] = {}

    for path in pack_files:
        pack = load_json(path, errors)
        if not isinstance(pack, dict):
            continue
        where = str(path.relative_to(ROOT))
        validate_pack(pack, where, errors)
        slug = pack.get("slug")
        if slug != path.parent.name:
            errors.append(f"{where}: slug '{slug}' must match folder '{path.parent.name}'")
        if slug in packs_by_slug:
            errors.append(f"{where}: duplicate slug '{slug}'")
        packs_by_slug[str(slug)] = pack

    if isinstance(catalog, dict):
        if catalog.get("schemaVersion") != 1:
            errors.append("data/catalog.json: schemaVersion must be 1")
        catalog_packs = catalog.get("packs")
        if not isinstance(catalog_packs, list):
            errors.append("data/catalog.json: packs must be a list")
        else:
            seen: set[str] = set()
            for index, pack in enumerate(catalog_packs):
                where = f"data/catalog.json packs[{index}]"
                if not isinstance(pack, dict):
                    errors.append(f"{where}: must be an object")
                    continue
                validate_pack(pack, where, errors)
                slug = str(pack.get("slug"))
                if slug in seen:
                    errors.append(f"{where}: duplicate slug '{slug}'")
                seen.add(slug)
                if packs_by_slug.get(slug) != pack:
                    errors.append(f"{where}: catalogue entry for '{slug}' does not match packs/{slug}/pack.json; run tools/build_catalog.py")
            missing_from_catalog = set(packs_by_slug) - seen
            if missing_from_catalog:
                errors.append(f"data/catalog.json: missing packs {sorted(missing_from_catalog)}; run tools/build_catalog.py")

    if errors:
        print("INVALID")
        for error in errors:
            print(f"error: {error}")
        return 1
    print(f"OK: {len(packs_by_slug)} pack(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
