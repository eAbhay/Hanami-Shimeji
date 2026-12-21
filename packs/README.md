# Packs

One folder per published pack:

```text
packs/<slug>/
├── pack.json          # metadata validated by schemas/pack.schema.json
├── preview.png        # still preview
├── preview.gif        # optional animated preview
└── contact-sheet.png  # optional QA sheet
```

Downloadable ZIPs are referenced from `pack.json`. Keep large ZIPs in release/object storage rather than git history where practical.

After adding or changing a pack, regenerate the catalogue:

```bash
python3 tools/build_catalog.py
python3 tools/validate_catalog.py
```
