#!/usr/bin/env python3
"""Release guardrails/helpers for .github/workflows/release.yml.

  release_prep.py check  <slug> <version>           # pack.json slug/version agree
  release_prep.py assets <slug>                     # print "<local path>\t<asset name>" lines
  release_prep.py verify <slug> <built.zip>         # built ZIP sha256/size == pack.json
  release_prep.py notes  <slug> <prerelease:true|false>   # release notes to stdout
  release_prep.py title  <slug> <prerelease:true|false>   # release title to stdout

Asset names come from the basenames of pack.json download/preview URLs, so the
catalogue URLs and the release assets cannot drift apart.
"""
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent


def load(slug):
    return json.loads((ROOT / "packs" / slug / "pack.json").read_text())


def base(url):
    return Path(urlparse(url).path).name


def main():
    cmd, slug, *rest = sys.argv[1:]
    pack = load(slug)
    if pack["slug"] != slug:
        sys.exit(f"pack.json slug {pack['slug']!r} != {slug!r}")
    if cmd == "check":
        if pack["version"] != rest[0]:
            sys.exit(f"version mismatch: input {rest[0]!r} vs pack.json {pack['version']!r}; update the catalogue first")
        tag = f"{slug}-v{rest[0]}"
        if f"/releases/download/{tag}/" not in pack["download"]["url"]:
            sys.exit(f"pack.json download URL does not point at tag {tag}")
    elif cmd == "assets":
        d = pack["download"]["url"]
        print(f"packs/{slug}/dist/{base(d)}\t{base(d)}")
        for url in pack["preview"].values():
            print(f"packs/{slug}/{base(url)}\t{base(url)}")
    elif cmd == "verify":
        data = Path(rest[0]).read_bytes()
        got = hashlib.sha256(data).hexdigest()
        want = pack["download"]["sha256"]
        if got != want or len(data) != pack["download"]["sizeBytes"]:
            sys.exit(f"BUILT ZIP DOES NOT MATCH CATALOGUE: sha256 {got} vs {want}, "
                     f"size {len(data)} vs {pack['download']['sizeBytes']}. "
                     "Update pack.json + rerun tools/build_catalog.py first.")
        print(f"OK sha256={got} size={len(data)}")
    elif cmd == "title":
        beta = rest[0] == "true"
        print(f"{pack['name']} v{pack['version']}" + (" (beta)" if beta else ""))
    elif cmd == "notes":
        beta = rest[0] == "true"
        zipname = base(pack["download"]["url"])
        lines = []
        if beta:
            lines += ["Beta release for testing with the Hanami app. Not a public launch yet.", ""]
        lines += [pack["description"], "",
                  f"Download {zipname} and import it into Hanami. SHA-256: {pack['download']['sha256']}", "",
                  pack["attribution"]]
        print("\n".join(lines))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
