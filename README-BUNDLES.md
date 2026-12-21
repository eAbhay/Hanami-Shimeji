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
3. Commit and push: `git add -A && git commit -m "Add pack bundles" && git push`

Dry run first if you like: `python3 tools/publish_bundles.py`
One pack only: add `--only <slug>`. Needs python3 + Pillow, gh logged in.
