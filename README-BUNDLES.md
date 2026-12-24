# Shimeji bundles drop folder

Razor puts every finished pack bundle in this folder, mirroring repo
paths (`packs/<slug>/...`). To publish:

1. Download `shimeji-bundles.zip` from razor and unzip it into the
   root of your Hanami-Shimeji checkout (overwrite when asked).
2. Run: `python3 tools/publish_bundles.py --write --release`
   It reads every `packs/*/pack.json`, rebuilds each ZIP from source
   frames, validates all 46 frames, fixes pack.json sha/size if
   stale, rebuilds `data/catalog.json`, and creates any missing
   GitHub beta (pre-)release with ZIP + preview assets. Existing
   releases are skipped; stable releases are never touched.
   Each built ZIP is normalised by `tools/canon_zip.py` first, so its
   SHA-256 is the same whether it was built on Windows, macOS or Linux.
3. Commit and push once: `git add -A && git commit -m "Add pack bundles" && git push`

## Commit first, release after

Releases can be made after the commit; the second run leaves the tree clean:

```
python3 tools/publish_bundles.py --zip <bundles.zip> --write   # merge, build, fix sha, rebuild catalogue
git add -A && git commit -m "Add pack bundles" && git push      # one push
python3 tools/publish_bundles.py --release                      # one silent pre-release per pack
git status                                                      # clean
```

`--write --release` also works in the second step: `build_catalog.py`
only changes `data/catalog.json` (including `generatedAt`) when the pack
metadata changed, so rerunning it after the commit does not dirty the tree.

## What runs on GitHub

- `--release` creates **one silent pre-release per pack** (tag
  `<slug>-v<version>`); the catalogue download URLs point at these. It
  runs `gh release create`, which pushes a tag. Tag pushes do **not**
  start any workflow (Validate and Deploy site only run for pushes to
  `main` and for pull requests).
- A bulk publish is therefore **one push to `main` = one Validate run
  and one Deploy site run**, however many packs it contains.
- Validate checks the catalogue (`tools/validate_catalog.py`) and that
  the tools compile. It does not rebuild pack ZIPs; the ZIP checksum in
  `pack.json` is written by `publish_bundles.py` and the manual
  `release.yml` workflow re-checks it before it touches a release.

Dry run first if you like: `python3 tools/publish_bundles.py`
One pack only: add `--only <slug>`. Needs python3 + Pillow, gh logged in.
