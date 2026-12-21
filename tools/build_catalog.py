#!/usr/bin/env python3
"""Build data/catalog.json from packs/*/pack.json."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    packs = []
    for path in sorted((ROOT / "packs").glob("*/pack.json")):
        packs.append(json.loads(path.read_text(encoding="utf-8")))
    packs.sort(key=lambda pack: (str(pack.get("publishedAt", "")), str(pack.get("name", "")).lower()), reverse=True)
    catalog = {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "packs": packs,
    }
    out = ROOT / "data" / "catalog.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} with {len(packs)} pack(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
