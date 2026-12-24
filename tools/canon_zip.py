#!/usr/bin/env python3
"""Rewrite a pack ZIP into its canonical byte form, in place.

  canon_zip.py <file.zip> [<file.zip> ...]

Pack ZIPs are built by each pack's own packs/<slug>/src/build_pack.py, which
arrives in bundles and is overwritten on every publish. Python's zipfile
records the creating OS in every entry header (create_system: 0 on Windows,
3 on Linux/macOS), so the same frames give a different SHA-256 on another
machine. Normalising here means the checksum no longer depends on which OS
built the ZIP or on whether a given build_pack.py pins that field.

Canonical form: entries in their existing order, same names and data, the
entry's own date_time, create_system 0, DEFLATED, no external attributes.
Idempotent: a ZIP already in this form is rewritten to identical bytes.
"""
import io
import sys
import zipfile
from pathlib import Path


def canonicalize(path):
    path = Path(path)
    with zipfile.ZipFile(path) as src:
        entries = [(i.filename, i.date_time, src.read(i)) for i in src.infolist()]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, date_time, data in entries:
            info = zipfile.ZipInfo(name, date_time)
            info.create_system = 0
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    path.write_bytes(buf.getvalue())


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        canonicalize(p)
        print(f"canonicalised {p}")


if __name__ == "__main__":
    main()
