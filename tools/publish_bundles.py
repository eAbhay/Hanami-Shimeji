#!/usr/bin/env python3
"""Publish every pack bundle found under packs/*/pack.json.

Bundle layout (what razor drops in, owner unzips into repo root):
    packs/<slug>/pack.json          metadata: name, version, download
                                    url/sha256/size, previews, rights
    packs/<slug>/src/frames/        shime1.png..shime46.png
    packs/<slug>/src/build_pack.py  rebuilds previews + dist/<Name>.zip
    packs/<slug>/preview.png|gif, preview-contact-sheet-full.png

Usage:
    python3 tools/publish_bundles.py --zip ~/Downloads/shimeji-bundles.zip --write --release
                                                  # unzip bundle (packs/ only) into repo, then publish
    python3 tools/publish_bundles.py              # dry run: build+validate+report
    python3 tools/publish_bundles.py --write      # also fix pack.json sha/size, rebuild catalogue
    python3 tools/publish_bundles.py --write --release
                                                  # also create missing GitHub pre-releases via gh
    python3 tools/publish_bundles.py --only omen-chibi --write --release

Idempotent: existing releases are skipped (use --clobber to re-upload
assets to an existing pre-release; never touches a stable release).
Requires: python3 + Pillow; gh CLI authenticated for --release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from canon_zip import canonicalize  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, text=True, capture_output=True, **kw)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="update pack.json sha/size + catalogue")
    ap.add_argument("--release", action="store_true", help="create missing GitHub pre-releases")
    ap.add_argument("--clobber", action="store_true", help="re-upload assets to existing pre-releases")
    ap.add_argument("--only", help="only this pack slug")
    ap.add_argument("--root", default=str(ROOT), help="repo root (default: script's repo)")
    ap.add_argument("--zip", dest="zip_path", help="bundle zip to merge first (only packs/ entries are extracted; docs/tools/readme ignored)")
    args = ap.parse_args()
    root = Path(args.root).resolve()

    if args.zip_path:
        zpath = Path(args.zip_path).expanduser()
        if not zpath.exists():
            print(f"zip not found: {zpath}")
            return 1
        merged = skipped = 0
        with zipfile.ZipFile(zpath) as zf:
            for info in zf.infolist():
                name = info.filename
                if info.is_dir():
                    continue
                # Accept packs/... at zip root or nested under one folder.
                parts = Path(name).parts
                if "packs" not in parts:
                    skipped += 1
                    continue
                rel = Path(*parts[parts.index("packs"):])
                if ".." in rel.parts:
                    skipped += 1
                    continue
                dest = root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
                merged += 1
        print(f"merged {merged} pack files from {zpath.name} (ignored {skipped} non-pack entries)")
        if not merged:
            print("no packs/ entries in zip; nothing merged")
            return 1

    pack_files = sorted((root / "packs").glob("*/pack.json"))
    if args.only:
        pack_files = [p for p in pack_files if p.parent.name == args.only]
    if not pack_files:
        print("no packs/*/pack.json found")
        return 1

    failures = []
    for pf in pack_files:
        pack_dir = pf.parent
        meta = json.loads(pf.read_text(encoding="utf-8"))
        slug, version = meta["slug"], meta["version"]
        tag = f"{slug}-v{version}"
        zip_name = Path(meta["download"]["url"]).name
        print(f"\n== {slug} v{version} (tag {tag}) ==")

        build = pack_dir / "src" / "build_pack.py"
        if build.exists():
            r = run([sys.executable, str(build)])
            if r.returncode:
                print(r.stdout, r.stderr)
                failures.append(f"{slug}: build_pack.py failed")
                continue
        dist_zip = pack_dir / "dist" / zip_name
        if not dist_zip.exists():
            failures.append(f"{slug}: {dist_zip} missing and no build produced it")
            continue
        # Bundled build_pack.py files differ in how they write ZIP headers (the
        # creating OS differs Windows vs Linux), so normalise: the recorded
        # sha256 must not depend on the machine that built the ZIP.
        canonicalize(dist_zip)

        validator = root / "tools" / "validate_pack.py"
        if validator.exists():
            r = run([sys.executable, str(validator), "--full", str(dist_zip)])
            print(r.stdout.strip() or r.stderr.strip())
            if r.returncode:
                failures.append(f"{slug}: validation failed")
                continue

        digest, size = sha256(dist_zip), dist_zip.stat().st_size
        if meta["download"].get("sha256") != digest or meta["download"].get("sizeBytes") != size:
            print(f"pack.json sha/size stale: {digest} {size}")
            if args.write:
                meta["download"]["sha256"], meta["download"]["sizeBytes"] = digest, size
                pf.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                print("pack.json updated")
            else:
                failures.append(f"{slug}: pack.json sha/size stale (rerun --write)")

        if args.release:
            view = run(["gh", "release", "view", tag, "--json", "isPrerelease"])
            assets = [str(dist_zip)] + [
                str(pack_dir / n)
                for n in ("preview.png", "preview.gif", "preview-contact-sheet-full.png")
                if (pack_dir / n).exists()
            ]
            if view.returncode == 0:
                is_pre = json.loads(view.stdout).get("isPrerelease")
                if args.clobber and is_pre:
                    r = run(["gh", "release", "upload", tag, *assets, "--clobber"])
                    print(r.stdout, r.stderr)
                    if r.returncode:
                        failures.append(f"{slug}: asset re-upload failed")
                else:
                    print(f"release {tag} exists ({'pre-release' if is_pre else 'STABLE - untouched'}), skipping")
            else:
                notes = (
                    f"Beta release for testing with the Hanami app. Not a public launch yet.\n\n"
                    f"{meta['description']}\n\n"
                    f"Download {zip_name} and import it into Hanami. SHA-256: {digest}\n\n"
                    f"{meta.get('attribution', '')}\n"
                )
                r = run(["gh", "release", "create", tag, *assets,
                         "--prerelease", "--title", f"{meta['name']} v{version} (beta)",
                         "--notes", notes])
                print(r.stdout, r.stderr)
                if r.returncode:
                    failures.append(f"{slug}: release create failed")

    if args.write:
        builder = root / "tools" / "build_catalog.py"
        if builder.exists():
            r = run([sys.executable, str(builder)])
            print(r.stdout.strip(), r.stderr.strip())
            if r.returncode:
                failures.append("catalogue build failed")

    if failures:
        print("\nFAILURES:")
        [print(" -", f) for f in failures]
        return 1
    print("\nOK: all bundles processed" + ("" if args.write else " (dry run)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
